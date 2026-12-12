from datetime import datetime

from ninja import Schema

from books.common import FileProvider


class ProvenanceImportOut(Schema):
    id: int
    provider: FileProvider
    imported_on: datetime
    filename: str
    results: dict
    is_processed: bool
    is_identified: bool


class ImportsList(Schema):
    imports: list[ProvenanceImportOut]
