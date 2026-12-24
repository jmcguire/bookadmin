from typing import Annotated, Literal

from ninja import FilterLookup, FilterSchema

from pipeline.common import FileProvider


class ImportsFilter(FilterSchema):
    provider: FileProvider | None = None

    q: Annotated[
        str | None,
        FilterLookup(
            [
                "filename__icontains",
            ]
        ),
    ] = None


type ImportSort = Literal[
    "id",
    "-id",
    "imported_on",
    "-imported_on",
    "filename",
    "-filename",
    "provider",
    "-provider",
]
