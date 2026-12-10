import structlog
from django.shortcuts import get_object_or_404
from ninja import NinjaAPI

from books.common import CatalogRecordType, bound_subroutine_name
from books.models import CatalogAuthor, CatalogEdition, CatalogWork
from books.results.results_catalog import (
    CatalogAuthorRecordResult,
    CatalogEditionRecordResult,
    CatalogWorkRecordResult,
)

logger = structlog.get_logger(__name__)

catalog_api = NinjaAPI()


@catalog_api.get(
    "{catalog_type}/{id}",
    response=CatalogAuthorRecordResult | CatalogEditionRecordResult | CatalogWorkRecordResult,
)
@bound_subroutine_name("api")
def get_catalog_record(request, catalog_type: CatalogRecordType, id: int):
    match catalog_type:
        case CatalogRecordType.AUTHOR:
            return get_object_or_404(CatalogAuthor, pk=id)
        case CatalogRecordType.WORK:
            return get_object_or_404(CatalogWork, pk=id)
        case CatalogRecordType.EDITIONS:
            return get_object_or_404(CatalogEdition, pk=id)


@catalog_api.get(
    "{catalog_type}",
    response=list[CatalogAuthorRecordResult]
    | list[CatalogEditionRecordResult]
    | list[CatalogWorkRecordResult],
)
@bound_subroutine_name("api")
def get_catalog_records(request, catalog_type: CatalogRecordType):
    match catalog_type:
        case CatalogRecordType.AUTHOR:
            return CatalogAuthor.objects.all()
        case CatalogRecordType.WORK:
            return CatalogWork.objects.all()
        case CatalogRecordType.EDITIONS:
            return CatalogEdition.objects.all()
