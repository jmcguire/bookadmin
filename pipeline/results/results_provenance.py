from ninja import Field, Schema

from pipeline.common import DataFormat, FileProvider, ProvenanceRecordType
from pipeline.models import ProvenanceRecord


class ProvenanceRecordResult(Schema):
    id: int
    external_id: str
    revision: int | None
    record_type: ProvenanceRecordType
    import_id: int = Field(alias="provenance_import.id")
    is_processed: bool


class ProvenanceRecordDetailResult(Schema):
    id: int
    external_id: str
    revision: int | None
    record_type: ProvenanceRecordType
    unprocessed_data: str
    data_format: DataFormat
    import_id: int = Field(alias="provenance_import.id")
    import_provider: FileProvider = Field(alias="provenance_import.provider")
    import_filename: str = Field(alias="provenance_import.filename")
    is_processed: bool
    processed_records: list[ProcessedRecordsSmallWithTypeResult]

    @staticmethod
    def resolve_processed_records(
        obj: ProvenanceRecord,
    ) -> list[ProcessedRecordsSmallWithTypeResult]:
        processed_records: list[ProcessedRecordsSmallWithTypeResult] = []
        processed_records.extend(
            [
                ProcessedRecordsSmallWithTypeResult(
                    id=processed_record.id,
                    record_title=processed_record.record_title,
                    type="author",
                )
                for processed_record in obj.processed_author.all()
            ]
        )
        processed_records.extend(
            [
                ProcessedRecordsSmallWithTypeResult(
                    id=processed_record.id,
                    record_title=processed_record.record_title,
                    type="edition",
                )
                for processed_record in obj.processed_edition.all()
            ]
        )
        processed_records.extend(
            [
                ProcessedRecordsSmallWithTypeResult(
                    id=processed_record.id, record_title=processed_record.record_title, type="work"
                )
                for processed_record in obj.processed_work.all()
            ]
        )

        return processed_records


class ProcessedRecordsSmallWithTypeResult(Schema):
    id: int
    record_title: str
    type: str
