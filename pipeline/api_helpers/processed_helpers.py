from typing import Annotated, Literal

from ninja import FilterLookup, FilterSchema

from pipeline.common import CatalogRecordType


class ProcessedRecordsFilter(FilterSchema):
    type: CatalogRecordType | None = None

    catalog_id: int | None = None

    q: Annotated[
        str | None,
        FilterLookup(
            [
                "record_title__icontains",
            ]
        ),
    ] = None


type ProcessedSort = Literal[
    "id",
    "-id",
    "provenance_record_id",
    "-provenance_record_id",
    "record_title",
    "-record_title",
    "type",
    "-type",
]
