from ninja import Schema
from pydantic import BaseModel

from books.common import FileProvider
from books.results.results_imports import ProvenanceImportResult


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
    size: int
    imp: ProvenanceImportResult | None


class FileList(Schema):
    files: list[FileListItem]
