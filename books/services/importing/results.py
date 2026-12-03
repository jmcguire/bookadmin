from enum import StrEnum, auto

from ninja import ModelSchema, Schema
from pydantic import BaseModel

from books.models import ProvenanceImport


class FileProvider(StrEnum):
    openlibrary = auto()
    onix = auto()


class FileImportStats(BaseModel):
    size: int = 0
    lines: int = 0
    success: int = 0
    failed: int = 0
    already_exists: int = 0

    # todo eventually have detailed results: a success file and a failure file, that says precisely what succeeded and what failed and why


class FileImportResults(Schema):
    import_id: int
    file_stats: FileImportStats
    import_stats: dict


class FileListItem(Schema):
    file: str
    provider: FileProvider
    imp: ProvenanceImportOut | None


class FileList(Schema):
    files: list[FileListItem]


class ImportsList(Schema):
    imports: list[ProvenanceImportOut]


class ProvenanceImportOut(ModelSchema):
    stats: dict

    class Meta:
        model = ProvenanceImport
        fields = ["id", "provider", "uri", "imported_on", "filename", "results"]

    @staticmethod
    def resolve_stats(obj):
        return obj.stats()
