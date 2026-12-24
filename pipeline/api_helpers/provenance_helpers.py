from typing import Annotated, Literal

from ninja import FilterLookup, FilterSchema

from pipeline.common import FileProvider, ProvenanceRecordType


class ProvenanceRecordsFilter(FilterSchema):
    provider: Annotated[FileProvider | None, FilterLookup(["provenance_import__provider"])] = None

    record_type: ProvenanceRecordType | None = None

    import_id: Annotated[int | None, FilterLookup(["provenance_import_id"])] = None

    q: Annotated[
        str | None,
        FilterLookup(
            [
                "external_id__icontains",
            ]
        ),
    ] = None


type ProvenanceSort = Literal[
    "id",
    "-id",
    "external_id",
    "-external_id",
    "record_type",
    "-record_type",
]
