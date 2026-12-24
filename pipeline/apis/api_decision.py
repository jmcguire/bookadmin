from django.shortcuts import get_object_or_404
from ninja import NinjaAPI
from ninja.errors import HttpError

from pipeline.common import bound_subroutine_name
from pipeline.controllers.decision.decision_author_controller import DecisionAuthorController
from pipeline.controllers.decision.decision_edition_controller import DecisionEditionController
from pipeline.controllers.decision.decision_work_controller import DecisionWorkController
from pipeline.models import CatalogAuthor, CatalogEdition, CatalogWork
from pipeline.results.results_decision import DecisionResult, DecisionResults

decision_api = NinjaAPI()


@decision_api.post("authors/{author_id}", response=DecisionResult)
@bound_subroutine_name("api")
def map_author(request, author_id: int):
    catalog_author = get_object_or_404(CatalogAuthor, pk=author_id)
    author_controller = DecisionAuthorController()
    return author_controller.decide_single(catalog_author)


@decision_api.post("authors", response=DecisionResults)
@bound_subroutine_name("api")
def map_authors(request):
    if CatalogAuthor.objects.count() == 0:
        raise HttpError(404, "no author catalog records exist")

    author_controller = DecisionAuthorController()
    return author_controller.decide_all()


@decision_api.post("works/{work_id}", response=DecisionResult)
@bound_subroutine_name("api")
def map_work(request, work_id: int):
    catalog_work = get_object_or_404(CatalogWork, pk=work_id)
    work_controller = DecisionWorkController()
    return work_controller.decide_single(catalog_work)


@decision_api.post("works", response=DecisionResults)
@bound_subroutine_name("api")
def map_works(request):
    if CatalogWork.objects.count() == 0:
        raise HttpError(404, "no work catalog records exist")

    work_controller = DecisionWorkController()
    return work_controller.decide_all()


@decision_api.post("editions/{edition_id}", response=DecisionResult)
@bound_subroutine_name("api")
def map_edition(request, edition_id: int):
    catalog_edition = get_object_or_404(CatalogEdition, pk=edition_id)
    edition_controller = DecisionEditionController()
    return edition_controller.decide_single(catalog_edition)


@decision_api.post("editions", response=DecisionResults)
@bound_subroutine_name("api")
def map_editions(request):
    if CatalogEdition.objects.count() == 0:
        raise HttpError(404, "no editions catalog records exist")

    edition_controller = DecisionEditionController()
    return edition_controller.decide_all()
