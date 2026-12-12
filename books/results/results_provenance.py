from ninja import Field, Schema

from books.common import DataFormat, FileProvider, ProvenanceRecordType


class ProvenanceRecordResult(Schema):
    id: int
    external_id: str
    revision: int
    record_type: ProvenanceRecordType
    import_id: int = Field(alias="provenance_import.id")
    is_processed: bool


class ProvenanceRecordDetailResult(Schema):
    id: int
    external_id: str
    revision: int
    record_type: ProvenanceRecordType
    unprocessed_data: str
    data_format: DataFormat
    import_id: int = Field(alias="provenance_import.id")
    import_provider: FileProvider = Field(alias="provenance_import.provider")
    import_filename: str = Field(alias="provenance_import.filename")
    is_processed: bool
