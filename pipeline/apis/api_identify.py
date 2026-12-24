from django.shortcuts import get_object_or_404
from ninja import NinjaAPI
from ninja.errors import HttpError

from pipeline.common import bound_subroutine_name
from pipeline.controllers.identitymapping.author_controller import AuthorController
from pipeline.controllers.identitymapping.edition_controller import EditionController
from pipeline.controllers.identitymapping.work_controller import WorkController
from pipeline.models import ProcessedAuthor, ProcessedEdition, ProcessedWork
from pipeline.results.results_identity import AuthorConnections, IdentifyResult, IdentifyResults

identitymapping_api = NinjaAPI()


@identitymapping_api.post("authors/{author_id}", response=IdentifyResult)
@bound_subroutine_name("api")
def map_author(request, author_id: int):
    processed_author = get_object_or_404(ProcessedAuthor, pk=author_id)
    author_controller = AuthorController()
    return author_controller.identify_single(processed_author)


@identitymapping_api.post("authors", response=IdentifyResults)
@bound_subroutine_name("api")
def map_authors(request):
    if ProcessedAuthor.objects.count() == 0:
        raise HttpError(404, "no author processed records exist")

    author_controller = AuthorController()
    return author_controller.identify_all()


@identitymapping_api.post("works/{work_id}", response=IdentifyResult)
@bound_subroutine_name("api")
def map_work(request, work_id: int):
    processed_work = get_object_or_404(ProcessedWork, pk=work_id)
    work_controller = WorkController()
    return work_controller.identify_single(processed_work)


@identitymapping_api.post("works", response=IdentifyResults)
@bound_subroutine_name("api")
def map_works(request):
    if ProcessedWork.objects.count() == 0:
        raise HttpError(404, "no work processed records exist")

    work_controller = WorkController()
    return work_controller.identify_all()


@identitymapping_api.post("editions/{edition_id}", response=IdentifyResult)
@bound_subroutine_name("api")
def map_edition(request, edition_id: int):
    processed_edition = get_object_or_404(ProcessedEdition, pk=edition_id)
    edition_controller = EditionController()
    return edition_controller.identify_single(processed_edition)


@identitymapping_api.post("editions", response=IdentifyResults)
@bound_subroutine_name("api")
def map_editions(request):
    if ProcessedEdition.objects.count() == 0:
        raise HttpError(404, "no editions processed records exist")

    edition_controller = EditionController()
    return edition_controller.identify_all()


@identitymapping_api.post("author-connections", response=AuthorConnections)
@bound_subroutine_name("api")
def map_author_connections(request):
    edition_controller = EditionController()
    work_controller = WorkController()

    edition_stats = edition_controller.map_authors()
    work_stats = work_controller.map_authors()

    return AuthorConnections(edition=edition_stats, work=work_stats)
