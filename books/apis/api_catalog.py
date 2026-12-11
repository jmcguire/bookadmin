import structlog
from django.shortcuts import get_object_or_404
from ninja import NinjaAPI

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
@bound_subroutine_name("api")
def get_catalog_author_records(request):
    return CatalogAuthor.objects.all()


@catalog_api.get("works", response=list[CatalogWorkRecordResult])
@bound_subroutine_name("api")
def get_catalog_work_records(request):
    return CatalogWork.objects.all()


@catalog_api.get("editions", response=list[CatalogEditionRecordResult])
@bound_subroutine_name("api")
def get_catalog_edition_records(request):
    return CatalogEdition.objects.all()
