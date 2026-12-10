from django.db import models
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
    AUTHOR = "author", "Author"
    TRANSLATOR = "translator", "Translator"
    INTRODUCTION = "introduction", "Introduction"
    EDITOR = "editor", "Editor"
    FORWARD = "forward", "Forward"
    AFTERWORD = "afterwared", "Afterward"
    ILLUSTRATOR = "illustrator", "Illustrator"
    PREFACE = "preface", "PreFace"
    OTHER = "other", "Other"


# other


def bound_subroutine_name(key: str):
    def decorator(func):
        return bound_contextvars(**{key: func.__name__})(func)

    return decorator
