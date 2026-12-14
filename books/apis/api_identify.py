from ninja import NinjaAPI
from ninja.errors import HttpError

from books.common import bound_subroutine_name
from books.controllers.identitymapping.author_controller import AuthorController
from books.controllers.identitymapping.edition_controller import EditionController
from books.controllers.identitymapping.work_controller import WorkController
from books.models import ProcessedAuthor, ProcessedEdition, ProcessedWork
from books.results.results_identity import AuthorConnections, IdentifyResults

identitymapping_api = NinjaAPI()


@identitymapping_api.post("authors", response=IdentifyResults)
@bound_subroutine_name("api")
def map_authors(request):
    if ProcessedAuthor.objects.count() == 0:
        raise HttpError(404, "no author processed records exist")

    author_controller = AuthorController()
    return author_controller.identify_all()


@identitymapping_api.post("works", response=IdentifyResults)
@bound_subroutine_name("api")
def map_works(request):
    if ProcessedWork.objects.count() == 0:
        raise HttpError(404, "no work processed records exist")

    work_controller = WorkController()
    return work_controller.identify_all()


@identitymapping_api.post("editions", response=IdentifyResults)
@bound_subroutine_name("api")
def map_editions(request):
    if ProcessedEdition.objects.count() == 0:
        raise HttpError(404, "no editions processed records exist")

    edition_controller = EditionController()
    return edition_controller.identify_all()


@identitymapping_api.post("editions", response=AuthorConnections)
@bound_subroutine_name("api")
def map_author_connections(request):
    edition_controller = EditionController()
    work_controller = WorkController()

    edition_stats = edition_controller.map_authors()
    work_stats = work_controller.map_authors()

    return AuthorConnections(edition=edition_stats, work=work_stats)
