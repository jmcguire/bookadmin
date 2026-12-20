import re
import unicodedata

from django.db import models
from ninja import Schema
from structlog.contextvars import bound_contextvars

# enums


class ProvenanceRecordType(models.TextChoices):
    AUTHOR = "author", "Author"
    EDITION = "edition", "Edition"
    WORK = "work", "Work"
    PRODUCT = "product", "Product"


class CatalogRecordType(models.TextChoices):
    AUTHOR = "author", "Author"
    EDITION = "edition", "Edition"
    WORK = "work", "Work"


class FileProvider(models.TextChoices):
    OPENLIBRARY = "openlibrary", "Open Library"
    ONIX = "onix", "Onix"


class DataFormat(models.TextChoices):
    JSON = "json", "JSON"
    XML = "xml", "XML"


class ContributorRole(models.TextChoices):
    ADAPTOR = "adaptor", "Adaptor"
    AFTERWORD = "afterwared", "Afterward"
    ARTIST = "artist", "Artist"
    AUTHOR = "author", "Author"
    COMMENTARY = "commentary", "Commentary"
    COVER = "cover", "Cover or Jacket"
    EDITOR = "editor", "Editor"
    EPIGRAPH = "epigraph", "Epigraph"
    EPILOGUE = "epilogue", "Epilogue"
    FOREWARD = "foreward", "Foreward"
    GRAPHIC = "graphic", "Graphic Artist or Designer"
    ILLUSTRATOR = "illustrator", "Illustrator"
    INTRODUCTION = "introduction", "Introduction"
    NARRATOR = "narrator", "Narrator"
    OTHER = "other", "Other"
    PHOTOGRAPHER = "photographer", "Photographer"
    PREFACE = "preface", "Preface"
    PROLOGUE = "prologue", "Prologue"
    TRANSLATOR = "translator", "Translator"


# other


def bound_subroutine_name(key: str):
    def decorator(func):
        return bound_contextvars(**{key: func.__name__})(func)

    return decorator


class DateSeries(Schema):
    isodate: str | None = None
    year: int | None = None
    century: int | None = None
    year_for_matching: int | None = None


def normalize_for_matching(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.casefold())
    s = "".join(c for c in s if not unicodedata.category(c).startswith("M"))
    s = re.sub(r"[^\w\s]|_", " ", s)
    return " ".join(s.split())


def year_to_century(year: int) -> int:
    century = (abs(year) - 1) // 100 + 1
    return -century if year < 0 else century


def century_to_year(century: int) -> int:
    return century * 100 if century < 0 else (century - 1) * 100 + 1
