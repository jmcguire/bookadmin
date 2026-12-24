from ninja import Field, Schema

from pipeline.common import CatalogRecordType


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
    identity_id: int | None = Field(alias="identity.catalog_author.id", default=None)
    identity_name: str | None = Field(alias="identity.catalog_author.sort_name", default=None)
    identity_override: bool | None = Field(alias="identity.manual_override", default=None)


class ProcessedWorkDetailResult(Schema):
    id: int
    record_title: str
    data: dict
    provenance_record_id: int
    provenance_external_id: str = Field(alias="provenance_record.external_id")
    import_id: int = Field(alias="provenance_record.provenance_import_id")
    identity_id: int | None = Field(alias="identity.catalog_work.id", default=None)
    identity_name: str | None = Field(alias="identity.catalog_work.title", default=None)
    identity_override: bool | None = Field(alias="identity.manual_override", default=None)


class ProcessedEditionDetailResult(Schema):
    id: int
    record_title: str
    data: dict
    provenance_record_id: int
    provenance_external_id: str = Field(alias="provenance_record.external_id")
    import_id: int = Field(alias="provenance_record.provenance_import_id")
    identity_id: int | None = Field(alias="identity.catalog_edition.id", default=None)
    identity_name: str | None = Field(alias="identity.catalog_edition.title", default=None)
    identity_override: bool | None = Field(alias="identity.manual_override", default=None)
