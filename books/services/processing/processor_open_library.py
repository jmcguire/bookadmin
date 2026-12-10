import json
import re
from abc import ABC, abstractmethod
from datetime import date

import isbnlib
import structlog

from books.common import ProvenanceRecordType
from books.models import ProcessedAuthor, ProcessedEdition, ProcessedWork, ProvenanceRecord
from books.models.processed_data_schemas import (
    ProcessedAuthorData,
    ProcessedEditionData,
    ProcessedWorkData,
)

from .common import ThreeDates
from .processor_base import ProcessorBase

logger = structlog.get_logger(__name__)


class OpenLibraryTypeProcessorBase(ABC):
    def __init__(self):
        pass

    @abstractmethod
    def process(self, record: ProvenanceRecord, json_data: dict) -> bool:
        pass


class OpenLibraryProcessor(ProcessorBase):
    def process(self, provenance_record: ProvenanceRecord) -> bool:
        json_data: dict
        try:
            json_data = json.loads(provenance_record.unprocessed_data)
        except json.JSONDecodeError:
            logger.error("invalid json in unprocessed_data")
            return False

        record_type: ProvenanceRecordType
        try:
            record_type = ProvenanceRecordType(provenance_record.record_type)
        except ValueError:
            logger.error(
                "unknown record_type for ProvenanceRecord",
                record_type=provenance_record.record_type,
            )
            return False

        processor: OpenLibraryTypeProcessorBase

        match record_type:
            case ProvenanceRecordType.AUTHOR:
                processor = OpenLibraryAuthorProcessor()
            case ProvenanceRecordType.EDITION:
                processor = OpenLibraryEditionProcessor()
            case ProvenanceRecordType.WORK:
                processor = OpenLibraryWorkProcessor()
            case _:
                logger.error(
                    "openlibrary is not set up to handle this type of record",
                    record_type=record_type,
                )
                return False

        return processor.process(provenance_record, json_data)


class OpenLibraryAuthorProcessor(OpenLibraryTypeProcessorBase):
    def process(self, provenance_record: ProvenanceRecord, json_data: dict) -> bool:
        data = self.convert(json_data)
        if not data:
            logger.warning("unable to convert author provenance data", id=id)
            return False

        ProcessedAuthor.objects.update_or_create(
            provenance_record=provenance_record,
            defaults={
                "data": data.model_dump(),
                "record_title": data.name,
            },
        )

        return True

    def convert(self, author_json: dict | None) -> ProcessedAuthorData | None:
        # https://github.com/internetarchive/openlibrary-client/blob/master/olclient/schemata/author.schema.json
        if not author_json:
            return None

        author = ProcessedAuthorData()
        try:
            author.external_id = author_json["key"]
            author.revision = author_json["revision"]
            author.name = author_json["name"]  # or author_json["personal_name"]
        except KeyError, IndexError, TypeError, ValueError:
            return None

        # get the given name and family name
        if "," in author.name:
            author.family_name, author.given_name = author.name.split(",", 1)
        elif " " in author.name:
            author.given_name, author.family_name = author.name.split(" ", 1)
        else:
            author.family_name = author.name
            author.given_name = ""

        author.family_name = author.family_name.strip()
        author.given_name = author.given_name.strip()

        author.bio = author_json.get("bio", "")

        try:
            threedates = get_three_dates(author_json["birth_date"])
            author.birthday = threedates.thedate
            author.birthyear = threedates.year
            author.century_active = threedates.century
        except KeyError, IndexError, TypeError, ValueError:
            pass

        try:
            threedates = get_three_dates(author_json["death_date"])
            author.deathday = threedates.thedate
            author.deathyear = threedates.year
        except KeyError, IndexError, TypeError, ValueError:
            pass

        return author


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
        except KeyError, IndexError, TypeError:
            return None

        try:
            threedates: ThreeDates = get_three_dates(edition_json["publish_date"])
            edition.year_published = threedates.year
        except KeyError:
            pass

        edition.pages = edition_json.get("number_of_pages", None)

        try:
            edition.work = edition_json["works"][0]["key"]
            # for the edition-to-work table
            # todo, will this be multiple?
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

        # other fields to consider later
        # edition_json["full_title"]
        # edition_json["subtitle"]
        # edition_json["other_titles"]
        # edition_json["physical_format"]
        # edition_json["publish_country"]
        # edition_json["edition_name"]
        # edition_json["by_statement"] how the byline appears
        # edition_json["notes"] misc information

        # contributors can come from
        # edition_json["authors"] array of dict (which may have roles due to new formatting)
        # https://github.com/internetarchive/openlibrary/issues/12314?utm_source=chatgpt.com
        # edition_json["contributors"] array of dict with role/name
        # edition_json["contributions"] array of strings

        return edition


class OpenLibraryWorkProcessor(OpenLibraryTypeProcessorBase):
    def process(self, provenance_record: ProvenanceRecord, json_data: dict) -> bool:

        data = self.convert(json_data)
        if not data:
            logger.warning("unable to convert work provenance data", id=id)
            return False

        ProcessedWork.objects.update_or_create(
            provenance_record=provenance_record,
            defaults={"data": data.model_dump(), "record_title": data.title},
        )

        return True

    def convert(self, work_json: dict) -> ProcessedWorkData | None:
        # https://github.com/internetarchive/openlibrary-client/blob/master/olclient/schemata/work.schema.json
        if not work_json:
            return None

        work = ProcessedWorkData()
        try:
            work.external_id = work_json["key"]
            work.revision = work_json["revision"]
            work.title = work_json["title"]
        except KeyError, IndexError, TypeError:
            return None

        try:
            threedates: ThreeDates = get_three_dates(work_json["first_publish_date"])
            work.first_published_date = threedates.thedate
            work.first_published_year = threedates.year
            work.first_published_century = threedates.century
        except KeyError:
            pass

        try:
            if work_json["description"]["type"] == "/type/text":
                work.description = work_json["description"]["value"]
        except KeyError, IndexError, TypeError:
            pass

        try:
            if work_json["authors"][0]["type"]["key"] == "/type/author_role":
                work.author_id = work_json["authors"][0]["author"]["key"]
        except KeyError, IndexError, TypeError:
            pass

        try:
            # invalid per the schema, but i've seen it in real data
            if work_json["authors"][0]["type"] == "/type/author_role":
                work.author_id = work_json["authors"][0]["author"]["key"]
        except KeyError, IndexError, TypeError:
            pass

        return work


# these patterns correctly interpret 91% of works.first_published_date
# (and they're in order of frequency)
# of what's left, just getting a year is fine openlibrary (for now)

DATE_FORMATS = [
    "%B %D, %Y",
    "%B %d, %Y",
    "%B %Y",
    "%b %D, %Y",
    "%b %d, %Y",
    "%b %Y",
    "%B, %Y",
    "%d/%m/%Y",
]


def get_three_dates(mydate: str) -> ThreeDates:
    first_published_date: date | None = None
    for date_format in DATE_FORMATS:
        try:
            first_published_date = date.strptime(mydate, date_format)
            return ThreeDates(
                thedate=first_published_date.isoformat(),
                year=first_published_date.year,
                century=(first_published_date.year // 100) + 1,
            )
        except ValueError:
            continue

    match = re.search(r"\b\d{4}\b", mydate)
    if match:
        year = int(match.group())
        return ThreeDates(
            thedate=None,
            year=year,
            century=(year // 100) + 1,
        )

    return ThreeDates(
        thedate=None,
        year=None,
        century=None,
    )


# relevant strptime format codes
#
# %d: Day of the month, zero-padded (01, 02)
# %-d: Day of the month, no zero-padding (1, 2)
#
# %b: Abbreviated month name (Jan, Feb)
# %B: Full month name (January, February)
# %m: Month as zero-padded decimal (01, 02)
# %-m: Month as decimal number (1, 2)
#
# %y: Year without century, zero-padded (99, 00)
# %Y: Year with century (2000, 1999)
