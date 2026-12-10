import structlog
from django.shortcuts import get_object_or_404
from ninja import NinjaAPI

from books.common import bound_subroutine_name, ProvenanceRecordType

logger = structlog.get_logger(__name__)

process_api = NinjaAPI()


@process_api.get("unmapped:identifyandmap", response=None)
@bound_subroutine_name("api")
def identify_unmapped(request):
    pass
    # if ProcessedEdition.objects.count() == 0:
    #    raise HttpError(404, "no editions processed records exist")
    # edition_controller = EditionController()
    # return edition_controller.identify_all()


@process_api.get("unmapped", response=None)
@bound_subroutine_name("api")
def list_unmapped(request):
    pass


@process_api.get("{type}/{id}:identifyandmap", response=None)
@bound_subroutine_name("api")
def get_processed(request, provider: ProvenanceRecordType, id: int):
    pass


@process_api.get("{type}/{id}", response=None)
@bound_subroutine_name("api")
def get_processed(request, provider: ProvenanceRecordType,id: int):


@process_api.get("", response=None)
@bound_subroutine_name("api")
def list_processed(request):
    pass
