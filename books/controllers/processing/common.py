import re
import unicodedata
from datetime import date

import structlog
from ninja import Schema
from ninja.errors import HttpError

from books.common import ContributorRole, FileProvider
from books.controllers.processing.processor import ProcessController
from books.controllers.processing.processor_base import ProcessorBase
from books.models import ProvenanceImport

logger = structlog.get_logger(__name__)


def get_process_controller_by_imp(imp: ProvenanceImport) -> ProcessController:
    provider: FileProvider
    try:
        provider = FileProvider(imp.provider)
    except ValueError:
        logger.error(
            "unknown provider for import",
            import_id=imp.id,
            provider=imp.provider,
        )
        # todo: shouldn't raise http error here, should return none instead
        raise HttpError(400, "unknown provider for import")

    processor_type: ProcessorBase

    match provider:
        case FileProvider.OPENLIBRARY:
            from .processor_open_library import OpenLibraryProcessor

            processor_type = OpenLibraryProcessor()
        case FileProvider.ONIX:
            from .processor_onix import OnixProcessor

            processor_type = OnixProcessor()

    return ProcessController(processor_type)


# these represent the contributor roles most likely to be seen, not literally everything
contributor_roles_map = {
    "adaptation of original work by": ContributorRole.ADAPTOR,
    "adaptation": ContributorRole.ADAPTOR,
    "adapter": ContributorRole.ADAPTOR,
    "additional author (this edition)": ContributorRole.AUTHOR,
    "afterword": ContributorRole.AFTERWORD,
    "arranger": ContributorRole.OTHER,
    "artist": ContributorRole.ARTIST,
    "ascribed author": ContributorRole.AUTHOR,
    "assistant editor": ContributorRole.EDITOR,
    "associate editor": ContributorRole.EDITOR,
    "attributed author": ContributorRole.AUTHOR,
    "author artist": ContributorRole.ARTIST,
    "author compiler": ContributorRole.OTHER,
    "author editor": ContributorRole.EDITOR,
    "author illustrator": ContributorRole.ILLUSTRATOR,
    "author name as appears on this edition": ContributorRole.AUTHOR,
    "author of introduction": ContributorRole.INTRODUCTION,
    "author photographer": ContributorRole.PHOTOGRAPHER,
    "author": ContributorRole.AUTHOR,
    "autor": ContributorRole.AUTHOR,
    "book design": ContributorRole.GRAPHIC,
    "book designer": ContributorRole.GRAPHIC,
    "chief editor": ContributorRole.EDITOR,
    "co-author": ContributorRole.AUTHOR,
    "collaborator": ContributorRole.OTHER,
    "colorist": ContributorRole.GRAPHIC,
    "commentary": ContributorRole.COMMENTARY,
    "compiler editor": ContributorRole.EDITOR,
    "compiler": ContributorRole.OTHER,
    "composer": ContributorRole.OTHER,
    "consulting editor": ContributorRole.EDITOR,
    "contributeur": ContributorRole.AUTHOR,
    "contributing artist": ContributorRole.ARTIST,
    "contributing editor": ContributorRole.EDITOR,
    "contributor": ContributorRole.AUTHOR,
    "coordinating author": ContributorRole.AUTHOR,
    "copy editor": ContributorRole.EDITOR,
    "cover and text design": ContributorRole.COVER,
    "cover art and illustrations": ContributorRole.COVER,
    "cover art": ContributorRole.COVER,
    "cover artist": ContributorRole.COVER,
    "cover design": ContributorRole.COVER,
    "cover photographs": ContributorRole.PHOTOGRAPHER,
    "designer": ContributorRole.GRAPHIC,
    "drawings": ContributorRole.ILLUSTRATOR,
    "ed and tr": ContributorRole.TRANSLATOR,
    "editor author": ContributorRole.EDITOR,
    "editor contributor": ContributorRole.EDITOR,
    "editor translator": ContributorRole.EDITOR,
    "editor writer of introduction": ContributorRole.EDITOR,
    "editor": ContributorRole.EDITOR,
    "editorial": ContributorRole.EDITOR,
    "epigraph": ContributorRole.EPIGRAPH,
    "epilogue": ContributorRole.EPILOGUE,
    "foreword": ContributorRole.FOREWARD,
    "general editor": ContributorRole.EDITOR,
    "graphic design": ContributorRole.GRAPHIC,
    "illus": ContributorRole.ILLUSTRATOR,
    "illustrator": ContributorRole.ILLUSTRATOR,
    "interior design": ContributorRole.GRAPHIC,
    "introduction": ContributorRole.INTRODUCTION,
    "jacket design": ContributorRole.COVER,
    "jacket photo": ContributorRole.PHOTOGRAPHER,
    "joint author": ContributorRole.AUTHOR,
    "joint comp": ContributorRole.OTHER,
    "joint ed": ContributorRole.EDITOR,
    "lettering": ContributorRole.GRAPHIC,
    "narrator": ContributorRole.NARRATOR,
    "narrator/reader": ContributorRole.NARRATOR,
    "notes by": ContributorRole.OTHER,
    "photograph": ContributorRole.PHOTOGRAPHER,
    "photographer": ContributorRole.PHOTOGRAPHER,
    "preface": ContributorRole.PREFACE,
    "project": ContributorRole.OTHER,
    "prologue": ContributorRole.PROLOGUE,
    "senior editor": ContributorRole.EDITOR,
    "series general editor": ContributorRole.EDITOR,
    "supervisor": ContributorRole.OTHER,
    "supposed author": ContributorRole.AUTHOR,
    "technical editor": ContributorRole.EDITOR,
    "translator": ContributorRole.TRANSLATOR,
    "writer of added commentary": ContributorRole.COMMENTARY,
    "writer of foreword": ContributorRole.FOREWARD,
    "writer of introduction": ContributorRole.INTRODUCTION,
    "writer of preface": ContributorRole.PREFACE,
    "writer of supplementary textual content": ContributorRole.COMMENTARY,
    "writer": ContributorRole.AUTHOR,
}


# todo: rename
class ThreeDates(Schema):
    thedate: str | None = None
    year: int | None = None
    century: int | None = None
    year_for_matching: int | None = None


# this is optimized for openlibrary, for now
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
                year_for_matching=first_published_date.year,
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
            year_for_matching=year,
        )

    # todo: might just be a centtury, like "20c."
    return ThreeDates(thedate=None, year=None, century=None, year_for_matching=None)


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


def normalize_for_matching(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.casefold())
    s = "".join(c for c in s if not unicodedata.category(c).startswith("M"))
    s = re.sub(r"[^\w\s]|_", " ", s)
    return " ".join(s.split())
