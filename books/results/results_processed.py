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
    is_identified: bool


class ProcessedAuthorDetailResult(Schema):
    id: int
    record_title: str
    data: dict
    provenance_record_id: int
    provenance_external_id: str = Field(alias="provenance_record.external_id")
    import_id: int = Field(alias="provenance_record.provenance_import_id")
    identity_id: int = Field(alias="identity.catalog_author.id")
    identity_name: str = Field(alias="identity.catalog_author.sort_name")
    identity_override: bool = Field(alias="identity.manual_override")


class ProcessedWorkDetailResult(Schema):
    id: int
    record_title: str
    data: dict
    provenance_record_id: int
    provenance_external_id: str = Field(alias="provenance_record.external_id")
    import_id: int = Field(alias="provenance_record.provenance_import_id")
    identity_id: int = Field(alias="identity.catalog_work.id")
    identity_name: str = Field(alias="identity.catalog_work.title")
    identity_override: bool = Field(alias="identity.manual_override")


class ProcessedEditionDetailResult(Schema):
    id: int
    record_title: str
    data: dict
    provenance_record_id: int
    provenance_external_id: str = Field(alias="provenance_record.external_id")
    import_id: int = Field(alias="provenance_record.provenance_import_id")
    identity_id: int = Field(alias="identity.catalog_edition.id")
    identity_name: str = Field(alias="identity.catalog_edition.title")
    identity_override: bool = Field(alias="identity.manual_override")
