import re

import isbnlib
import structlog

from catalog.common import ContributorRole
from pipeline.common import DateSeries, normalize_for_matching
from pipeline.models import ProcessedEdition, ProvenanceRecord
from pipeline.models.processed_data_schemas import (
    ProcessedContributor,
    ProcessedContributorID,
    ProcessedContributorIDWhere,
    ProcessedEditionData,
)

from .common import (
    contributor_roles_map,
    get_three_dates_from_openlibrary_data,
)
from .processor_open_library_base import OpenLibraryTypeProcessorBase

logger = structlog.get_logger(__name__)


class OpenLibraryEditionProcessor(OpenLibraryTypeProcessorBase):
    def process(self, provenance_record: ProvenanceRecord, json_data: dict) -> bool:

        data = self.convert(json_data)
        if not data:
            logger.warning("unable to convert edition provenance data", id=id)
            return False

        ProcessedEdition.objects.update_or_create(
            provenance_record=provenance_record,
            defaults={"data": data.model_dump(), "record_title": data.title},
        )

        return True

    def convert(self, edition_json: dict) -> ProcessedEditionData | None:
        # https://github.com/internetarchive/openlibrary-client/blob/master/olclient/schemata/edition.schema.json
        if not edition_json:
            return None

        edition = ProcessedEditionData()
        try:
            edition.external_id = edition_json["key"]
            edition.revision = edition_json["revision"]
            edition.title = edition_json["title"]
            edition.name_for_matching = normalize_for_matching(edition_json["title"])
        except KeyError, IndexError, TypeError:
            return None

        edition.subtitle = edition_json.get("subtitle", None)

        try:
            edition.description = edition_json["description"]["value"]
        except KeyError, IndexError, TypeError, ValueError:
            pass

        try:
            date_series: DateSeries = get_three_dates_from_openlibrary_data(
                edition_json["publish_date"]
            )
            edition.year_published = date_series.year
            edition.year_for_matching = date_series.year_for_matching
        except KeyError:
            pass

        edition.pages = edition_json.get("number_of_pages", None)

        try:
            edition.work = f"openlibrary:{edition_json['works'][0]['key']}"
            # for the edition-to-work table
            # despite being an array, this is never a multiple
        except KeyError, IndexError, TypeError:
            pass

        edition.identifiers["isbn13"] = []
        if "isbn_13" in edition_json:
            edition.identifiers["isbn13"].extend(edition_json["isbn_13"])
        if "isbn_10" in edition_json:
            isbns = [isbnlib.to_isbn13(isbn) for isbn in edition_json["isbn_10"]]
            edition.identifiers["isbn13"].extend(isbns)
        if "lccn" in edition_json:
            edition.identifiers["lccn"] = edition_json["lccn"]
        # also consider ocaid, oclc_numbers
        if "identifiers" in edition_json:
            edition.identifiers.update(edition_json["identifiers"])

        # edition_json["authors"] array of dicts with one key: "key"
        # (they may have roles due to new formatting https://github.com/internetarchive/openlibrary/issues/12314?utm_source=chatgpt.com )
        # (but we're ignoring that)
        for author in edition_json.get("authors", []):
            edition.contributors.append(
                ProcessedContributor(
                    role=ContributorRole.AUTHOR,
                    key=ProcessedContributorID(
                        where=ProcessedContributorIDWhere.OPENLIBRARY, id=author["key"]
                    ),
                )
            )

        # 200k of editions have contributors
        # (only .3%, which is unfortunate because it's a more structured than contributions)
        # edition_json["contributors"] is an array of dict with role and name keys
        for contributor in edition_json.get("contributors", []):
            role = contributor["role"].lower()
            if role in contributor_roles_map:
                edition.contributors.append(
                    ProcessedContributor(
                        role=contributor_roles_map[role],
                        name=normalize_for_matching(contributor["name"]),
                    )
                )
            # else: add as an author?

        # 10m (16%) of editions have "contributions"
        # edition_json["contributions"] is an array of strings
        for contributor in edition_json.get("contributions", []):
            # this could be anything
            # we only try to make it work if it looks like "name (role)"
            match = re.search(r"^(.+)\((\w+)\)", contributor)
            if match:
                name = match.group(1).rstrip()
                role = match.group(2).lower()
                if "role" in contributor_roles_map:
                    edition.contributors.append(
                        ProcessedContributor(
                            role=contributor_roles_map[role], name=normalize_for_matching(name)
                        )
                    )
                # else: add as an author?

        # fun fact 500k, ~1%, have multiple languages, which seems high
        edition.langs = [lang["key"][-3:] for lang in edition_json.get("languages", [])]

        try:
            # will this always be the same as works[0].key ?
            edition.translation_of_normalized = normalize_for_matching(
                edition_json["translation_of"]
            )
        except KeyError, IndexError, TypeError:
            pass

        return edition

        # other fields to consider later
        # edition_json["full_title"] - normally just title + subtitle
        # edition_json["other_titles"] - often blank
        # edition_json["work_titles"] - an extra title or two
        # edition_json["physical_format"]
        # edition_json["publish_country"]
        # edition_json["edition_name"] - e.g. "illustrated edition", "first mass market paperback"
        # edition_json["by_statement"] how the byline appears
        # edition_json["notes"] misc information
        # edition_json["type"] is always "/type/edition"
