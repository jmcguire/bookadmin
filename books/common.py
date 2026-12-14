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
