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

    # look for a 3-4 digit year (e.g. "1926", "approximately 390 B.C.") anywhere
    match = re.search(
        r"\b(\d{3,4})(?:\s+(B\.?\s*C\.?))?\b",
        mydate,
        flags=re.IGNORECASE,
    )
    if match:
        year = int(match.group(1))
        is_bc = match.group(2) is not None
        century = (year - 1) // 100 + 1

        if is_bc:
            year *= -1
            century *= -1

        return ThreeDates(
            thedate=None,
            year=year,
            century=century,
            year_for_matching=year,
        )

    # look for a 1-2 digit year (e.g. "90 B.C."), it'll only be at the end
    # there's not a lot of these
    match = re.search(
        r"\b(\d{1,2})(?:\s+(B\.?\s*C\.?))?$",
        mydate,
        flags=re.IGNORECASE,
    )
    if match:
        year = int(match.group(1))
        is_bc = match.group(2) is not None
        century = (year - 1) // 100 + 1

        if is_bc:
            year *= -1
            century *= -1

        return ThreeDates(
            thedate=None,
            year=year,
            century=century,
            year_for_matching=year,
        )

    # look for a  century notation (e.g. "17 cent.", "17/18th cent.", "5th cent. B. C.")
    match = re.search(
        r"\b(\d{1,2})(?:st|nd|rd|th)?\s+(?:century\b|cent\b\.?)(?:\s+(B\.?\s*C\.?))?",
        mydate,
        flags=re.IGNORECASE,
    )
    if match:
        century = int(match.group(1))
        is_bc = match.group(2) is not None

        year_for_matching: int
        if is_bc:
            year_for_matching = -century * 100
            century *= -1
        else:
            year_for_matching = (century - 1) * 100 + 1

        return ThreeDates(
            thedate=None,
            year=None,
            century=century,
            year_for_matching=year_for_matching,
        )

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


# sometimes an author's location is listen in a parenthetical in their name
# these are the most common, with at least 200 appearances in the data
name_parenthetical_to_country = {
    "Akademiia nauk SSSR": "SUN",
    "Argentina : Province": "ARG",
    "Argentina": "ARG",
    "Australia": "AUS",
    "Austria": "AUT",
    "Belgium": "BEL",
    "Bolivia": "BOL",
    "Boston, Mass.": "USA",
    "Brazil : State": "BRA",
    "Brazil": "BRA",
    "Brooklyn, New York, N.Y.": "USA",
    "Calif.": "USA",
    "Canada": "CAN",
    "Chicago, Ill.": "USA",
    "Chile": "CHL",
    "China": "CHN",
    "Colombia": "COL",
    "Conn.": "USA",
    "Denmark": "DNK",
    "Egypt": "EGY",
    "England": "GBR",
    "France": "FRA",
    "Germany": "DEU",
    "Great Britain": "GBR",
    "Ill.": "USA",
    "Ind.": "USA",
    "India : State": "IND",
    "India": "IND",
    "Indonesia : Kabupaten": "IDN",
    "Indonesia": "IDN",
    "Ireland": "IRL",
    "Israel": "ISR",
    "Italy": "ITA",
    "Japan": "JPN",
    "Korea": "KOR",
    "London, England": "GBR",
    "London": "GBR",
    "Mass.": "USA",
    "Md.": "USA",
    "Me.": "USA",
    "Mexico : State": "MEX",
    "Mexico": "MEX",
    "Mich.": "USA",
    "Minn.": "USA",
    "Mo.": "USA",
    "N.C.": "USA",
    "N.J.": "USA",
    "N.Y.": "USA",
    "Netherlands": "NLD",
    "New York, N.Y.": "USA",
    "New York": "USA",
    "Nigeria": "NGA",
    "Ohio": "USA",
    "Ont.": "CAN",
    "Or.": "USA",
    "Pa.": "USA",
    "Pakistan": "PAK",
    "Paris, France": "FRA",
    "Paris": "FRA",
    "Peru": "PER",
    "Philadelphia, Pa.": "USA",
    "Philippines": "PHL",
    "Poland": "POL",
    "Portugal": "PRT",
    "Québec": "CAN",
    "R.S.F.S.R.": "RUS",
    "Russia": "RUS",
    "Scotland": "GBR",
    "South Africa": "ZAF",
    "Soviet Union": "SUN",
    "Spain": "ESP",
    "Sweden": "SWE",
    "Switzerland": "CHE",
    "Taiwan": "TWN",
    "Tel Aviv, Israel": "ISR",
    "Tex.": "USA",
    "Thailand": "THA",
    "Toronto, Ont.": "CAN",
    "Turkey": "TUR",
    "U S ": "USA",
    "U.S.": "USA",
    "Uruguay": "URY",
    "Va.": "USA",
    "Venezuela": "VEN",
    "Vietnam": "VNM",
    "Wales": "GBR",
    "Wash.": "USA",
    "Washington, D.C.": "USA",
    "Wis.": "USA",
    # "Jerusalem": ???,
}

# sometimes an author's role is listen in a parenthetical in their name
# these are the most common, with at least 200 appearances in the data
name_parenthetical_to_role = {
    "artist": ContributorRole.ARTIST,
    "author": ContributorRole.AUTHOR,
    "ed.": ContributorRole.EDITOR,
    "ed": ContributorRole.EDITOR,
    "edited by": ContributorRole.EDITOR,
    "editor": ContributorRole.EDITOR,
    "editors": ContributorRole.EDITOR,
    "eds.": ContributorRole.EDITOR,
    "eds": ContributorRole.EDITOR,
    "historian": ContributorRole.OTHER,
    "illustrator": ContributorRole.ILLUSTRATOR,
    "novelist": ContributorRole.AUTHOR,
    "photographer": ContributorRole.PHOTOGRAPHER,
    "poet": ContributorRole.AUTHOR,
    "translator": ContributorRole.TRANSLATOR,
    "trans.": ContributorRole.TRANSLATOR,
    "writer": ContributorRole.AUTHOR,
}
