from typing import Annotated, Literal

from ninja import FilterLookup, FilterSchema


class CatalogAuthorsFilter(FilterSchema):
    q: Annotated[
        str | None,
        FilterLookup(
            [
                "given_name__icontains",
                "family_name__icontains",
            ]
        ),
    ] = None


class CatalogEditionsFilter(FilterSchema):
    q: Annotated[
        str | None,
        FilterLookup(
            [
                "title__icontains",
                "subtitle__icontains",
            ]
        ),
    ] = None


class CatalogWorksFilter(FilterSchema):
    q: Annotated[
        str | None,
        FilterLookup(
            [
                "title__icontains",
            ]
        ),
    ] = None


type AuthorSort = Literal[
    "id",
    "-id",
    "sort_name",
    "-sort_name",
    "birthday",
    "-birthday",
    "birthyear",
    "-birthyear",
    "num_sources",
    "-num_sources",
]

type EditionSort = Literal[
    "id",
    "-id",
    "title",
    "-title",
    "year_published",
    "-year_published",
    "num_sources",
    "-num_sources",
]

type WorkSort = Literal[
    "id",
    "-id",
    "title",
    "-title",
    "first_published_date",
    "-first_published_date",
    "first_published_year",
    "-first_published_year",
    "num_sources",
    "-num_sources",
]
