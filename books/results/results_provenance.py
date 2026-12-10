from ninja import ModelSchema

from books.models import ProvenanceRecord


class ProvenanceRecordResult(ModelSchema):
    class Meta:
        model = ProvenanceRecord
        fields = ["id", "external_id", "revision", "record_type", "unprocessed_data", "data_format"]

    # todo: provenance_import
