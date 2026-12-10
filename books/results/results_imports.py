from ninja import ModelSchema, Schema

from books.models import ProvenanceImport


class ProvenanceImportOut(ModelSchema):
    stats: dict

    class Meta:
        model = ProvenanceImport
        fields = ["id", "provider", "imported_on", "filename", "results"]


class ImportsList(Schema):
    imports: list[ProvenanceImportOut]
