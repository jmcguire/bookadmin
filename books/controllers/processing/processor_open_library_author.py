import re

import structlog

from books.common import ContributorRole
from books.models import ExternalIDtoProcessAuthor, ProcessedAuthor, ProvenanceRecord
from books.models.processed_data_schemas import ProcessedAuthorData

from .common import (
    get_three_dates,
    name_parenthetical_to_country,
    name_parenthetical_to_role,
    normalize_for_matching,
)
from .processor_open_library_base import OpenLibraryTypeProcessorBase

logger = structlog.get_logger(__name__)


class OpenLibraryAuthorProcessor(OpenLibraryTypeProcessorBase):
    def process(self, provenance_record: ProvenanceRecord, json_data: dict) -> bool:
        data = self.convert(json_data)
        if not data:
            logger.warning("unable to convert author provenance data", id=id)
            return False

        processed_author, _ = ProcessedAuthor.objects.update_or_create(
            provenance_record=provenance_record,
            defaults={
                "data": data.model_dump(),
                "record_title": data.name,
            },
        )

        ExternalIDtoProcessAuthor.objects.update_or_create(
            external_id="openlibrary:" + data.external_id,
            processed_author=processed_author,
        )

        return True

    def convert(self, author_json: dict | None) -> ProcessedAuthorData | None:
        # https://github.com/internetarchive/openlibrary-client/blob/master/olclient/schemata/author.schema.json
        if not author_json:
            return None

        author = ProcessedAuthorData()
        (name, nationality, forced_role) = self._parse_name(
            author_json["name"]
        )  # or author_json["personal_name"]

        try:
            author.external_id = author_json["key"]
            author.revision = author_json["revision"]
            author.name = name
        except KeyError, IndexError, TypeError, ValueError:
            return None

        author.forced_role = forced_role
        author.nationality = [nationality] if nationality else []

        # get the given name and family name
        if "," in author.name:
            author.family_name, author.given_name = author.name.split(",", 1)
        elif " " in author.name:
            author.given_name, author.family_name = author.name.split(" ", 1)
        else:
            author.family_name = ""
            author.given_name = author.name

        author.family_name = author.family_name.strip()
        author.given_name = author.given_name.strip()
        author.name_for_matching = normalize_for_matching(
            author.given_name + " " + author.family_name
        )

        try:
            author.bio = author_json["bio"]["value"]
        except KeyError, IndexError, TypeError, ValueError:
            pass

        try:
            # 20% have a birth_date
            threedates = get_three_dates(author_json["birth_date"])
            author.birthday = threedates.thedate
            author.birthyear = threedates.year
            author.century_active = threedates.century
            author.year_for_matching = threedates.year_for_matching
        except KeyError, IndexError, TypeError, ValueError:
            pass

        try:
            threedates = get_three_dates(author_json["death_date"])
            author.deathday = threedates.thedate
            author.deathyear = threedates.year
        except KeyError, IndexError, TypeError, ValueError:
            pass

        # author_json["alternate_names"] = [str]
        # author_json["fuller_name"] = str
        # author_json["personal_name"] = str
        return author

    def _parse_name(self, name: str) -> tuple[str, str | None, ContributorRole | None]:
        country = None
        role = None

        # some parentheticals are split, probably due to a lazy transformation
        name = re.sub(r"^ ([^(]+ \)) (.+) $", r"\2 \1", name, flags=re.VERBOSE)

        # names with a parenthetical in the middle, like "asdf (qwer) zxcv", are almost always government agencies
        # we leave the parenthetical, but if it's a country we'll translate it to a country code
        match = re.search(r"\( (.+) \) .+", name, re.VERBOSE)
        if match:
            paren = match.group(1)
            country = name_parenthetical_to_country.get(paren, None)
            return (name, country, role)

        # now look for, and remove, a parenthetical at the end
        match = re.search(r"^(.+) \( (.+) \) $", name, re.VERBOSE)
        if match:
            name = match.group(1).rstrip()
            paren = match.group(2).lower()
            country = name_parenthetical_to_country.get(paren, None)
            role = name_parenthetical_to_role.get(paren, None)

        return (name, country, role)
