from enum import StrEnum, auto

from structlog.contextvars import bound_contextvars


class CatalogType(StrEnum):
    AUTHOR = "author"
    EDITION = "edition"
    WORK = "work"
    WHOLE = "whole"


def bound_subroutine_name(key: str):
    def decorator(func):
        return bound_contextvars(**{key: func.__name__})(func)

    return decorator


class FileProvider(StrEnum):
    openlibrary = auto()
    onix = auto()
