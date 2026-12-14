from datetime import datetime

from ninja import Schema

from books.common import FileProvider
from books.models import ProvenanceImport


class ProvenanceImportResult(Schema):
    id: int
    provider: FileProvider
    imported_on: datetime
    filename: str
    is_processed: str
    is_identified: str


class ProvenanceImportDetailResult(Schema):
    id: int
    provider: FileProvider
    imported_on: datetime
    filename: str
    results: dict
    is_processed: str
    is_identified: str
    provenance_records: list[ProvenanceRecordSmallResult]

    @staticmethod
    def resolve_provenance_records(obj: ProvenanceImport) -> list[ProvenanceRecordSmallResult]:
        return [
            ProvenanceRecordSmallResult(
                id=provenance.id,
                external_id=provenance.external_id,
            )
            for provenance in obj.records.all()
        ]


class ProvenanceRecordSmallResult(Schema):
    id: int
    external_id: str


class ImportsList(Schema):
    imports: list[ProvenanceImportResult]
