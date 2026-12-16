import structlog
from django.db.models import Count
from django.shortcuts import get_object_or_404
from ninja import NinjaAPI, Query
from ninja.pagination import paginate

from books.api_helpers.catalog_helpers import (
    AuthorSort,
    CatalogAuthorsFilter,
    CatalogEditionsFilter,
    CatalogWorksFilter,
    EditionSort,
    WorkSort,
)
from books.common import bound_subroutine_name
from books.models import CatalogAuthor, CatalogEdition, CatalogWork
from books.results.results_catalog import (
    CatalogAuthorRecordDetailResult,
    CatalogAuthorRecordResult,
    CatalogEditionRecordDetailResult,
    CatalogEditionRecordResult,
    CatalogWorkRecordDetailResult,
    CatalogWorkRecordResult,
)

logger = structlog.get_logger(__name__)

catalog_api = NinjaAPI()

# individual endpoints


@catalog_api.get("authors/{id}", response=CatalogAuthorRecordDetailResult)
@bound_subroutine_name("api")
def get_catalog_author_record(request, id: int):
    return get_object_or_404(CatalogAuthor, pk=id)


@catalog_api.get("works/{id}", response=CatalogWorkRecordDetailResult)
@bound_subroutine_name("api")
def get_catalog_work_record(request, id: int):
    return get_object_or_404(CatalogWork, pk=id)


@catalog_api.get("editions/{id}", response=CatalogEditionRecordDetailResult)
@bound_subroutine_name("api")
def get_catalog_edition_record(request, id: int):
    return get_object_or_404(CatalogEdition, pk=id)


# listing endpoints


@catalog_api.get("authors", response=list[CatalogAuthorRecordResult])
@paginate
@bound_subroutine_name("api")
def list_catalog_author_records(
    request, filters: Query[CatalogAuthorsFilter], sort: AuthorSort = "-id"
):
    return (
        CatalogAuthor.objects.annotate(num_sources=Count("identities"))
        .filter(filters.get_filter_expression())
        .order_by(sort, "-id")
    )


@catalog_api.get("works", response=list[CatalogWorkRecordResult])
@paginate
@bound_subroutine_name("api")
def list_catalog_work_records(request, filters: Query[CatalogWorksFilter], sort: WorkSort = "-id"):
    return (
        CatalogWork.objects.annotate(num_sources=Count("identities"))
        .filter(filters.get_filter_expression())
        .order_by(sort, "-id")
    )


@catalog_api.get("editions", response=list[CatalogEditionRecordResult])
@paginate
@bound_subroutine_name("api")
def list_catalog_edition_records(
    request, filters: Query[CatalogEditionsFilter], sort: EditionSort = "-id"
):
    return (
        CatalogEdition.objects.annotate(num_sources=Count("identities"))
        .filter(filters.get_filter_expression())
        .order_by(sort, "-id")
    )
