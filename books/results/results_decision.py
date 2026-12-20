from enum import StrEnum, auto

from ninja import Schema


class DecisionResults(Schema):
    created: int = 0
    updated: int = 0
    kept: int = 0
    error: int = 0


class DecisionResult(StrEnum):
    created = auto()
    updated = auto()
    kept = auto()
    error = auto()
