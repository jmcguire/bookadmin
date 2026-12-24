import structlog
from django.db.models import Count
from django.shortcuts import get_object_or_404
from ninja import NinjaAPI, Query
from ninja.pagination import paginate

from pipeline.api_helpers.catalog_helpers import (
    AuthorSort,
    CatalogAuthorsFilter,
    CatalogEditionsFilter,
    CatalogWorksFilter,
    EditionSort,
    WorkSort,
)
from pipeline.common import bound_subroutine_name
from pipeline.controllers.decision.decision_author_controller import DecisionAuthorController
from pipeline.controllers.decision.decision_edition_controller import DecisionEditionController
from pipeline.controllers.decision.decision_work_controller import DecisionWorkController
from pipeline.models import CatalogAuthor, CatalogEdition, CatalogWork
from pipeline.results.results_catalog import (
    CatalogAuthorRecordDetailResult,
    CatalogAuthorRecordResult,
    CatalogEditionRecordDetailResult,
    CatalogEditionRecordResult,
    CatalogWorkRecordDetailResult,
    CatalogWorkRecordResult,
)
from pipeline.results.results_decision import DecisionResult

logger = structlog.get_logger(__name__)

catalog_api = NinjaAPI()

# actions on individual endpoints


@catalog_api.post("authors/{id}:decide", response=DecisionResult)
@bound_subroutine_name("api")
def decide_catalog_author_record(request, id: int):
    catalog_author = get_object_or_404(CatalogAuthor, pk=id)
    decision_controller = DecisionAuthorController()
    return decision_controller.decide_single(catalog_author)


@catalog_api.post("works/{id}:decide", response=DecisionResult)
@bound_subroutine_name("api")
def decide_catalog_work_record(request, id: int):
    catalog_work = get_object_or_404(CatalogWork, pk=id)
    decision_controller = DecisionWorkController()
    return decision_controller.decide_single(catalog_work)


@catalog_api.post("editions/{id}:decide", response=DecisionResult)
@bound_subroutine_name("api")
def decide_catalog_edition_record(request, id: int):
    catalog_edition = get_object_or_404(CatalogEdition, pk=id)
    decision_controller = DecisionEditionController()
    return decision_controller.decide_single(catalog_edition)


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
