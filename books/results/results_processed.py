from ninja import Field, Schema

from books.common import CatalogRecordType


class UnprocessedStats(Schema):
    provenance_records_count: int = 0
    processed_authors_count: int = 0
    processed_works_count: int = 0
    processed_editions_count: int = 0


class UnprocessedRecords(Schema):
    unprocessed_records: list[str] = []


class ProcessingStats(Schema):
    success: int = 0
    failure: int = 0


class ProcessedRecordResult(Schema):
    id: int
    type: CatalogRecordType
    record_title: str
    provenance_record_id: int
    provenance_external_id: str
    import_id: int


class ProcessedRecordDetailResult(Schema):
    id: int
    data: dict
    record_title: str
    provenance_record_id: int
    provenance_external_id: str | None = Field(alias="provenance_record.external_id")
    import_id: int = Field(alias="provenance_record.provenance_import_id")
