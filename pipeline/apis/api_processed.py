import structlog
from django.shortcuts import get_object_or_404
from ninja import NinjaAPI, Query
from ninja.pagination import paginate

from pipeline.api_helpers.processed_helpers import ProcessedRecordsFilter, ProcessedSort
from pipeline.api_helpers.unifed_processed_records import UnifedProcessedRecords
from pipeline.common import bound_subroutine_name
from pipeline.controllers.identitymapping.author_controller import AuthorController
from pipeline.controllers.identitymapping.edition_controller import EditionController
from pipeline.controllers.identitymapping.work_controller import WorkController
from pipeline.models import ProcessedAuthor, ProcessedEdition, ProcessedWork
from pipeline.results.results_identity import IdentifyResult
from pipeline.results.results_processed import (
    ProcessedAuthorDetailResult,
    ProcessedEditionDetailResult,
    ProcessedRecordResult,
    ProcessedWorkDetailResult,
)

logger = structlog.get_logger(__name__)

process_api = NinjaAPI()

# actions on individual enpoints


@process_api.post("author/{id}:identify", response=IdentifyResult)
@bound_subroutine_name("api")
def identify_processed_author(request, id: int):
    processed_author = get_object_or_404(ProcessedAuthor, pk=id)
    identity_controller = AuthorController()
    return identity_controller.identify_single(processed_author)


@process_api.post("work/{id}:identify", response=IdentifyResult)
@bound_subroutine_name("api")
def identify_processed_work(request, id: int):
    processed_work = get_object_or_404(ProcessedWork, pk=id)
    identity_controller = WorkController()
    return identity_controller.identify_single(processed_work)


@process_api.post("edition/{id}:identify", response=IdentifyResult)
@bound_subroutine_name("api")
def identify_processed_edition(request, id: int):
    processed_edition = get_object_or_404(ProcessedEdition, pk=id)
    identity_controller = EditionController()
    return identity_controller.identify_single(processed_edition)


# individual enpoints


@process_api.get("author/{id}", response=ProcessedAuthorDetailResult)
@bound_subroutine_name("api")
def get_processed_author(request, id: int):
    return get_object_or_404(ProcessedAuthor, pk=id)


@process_api.get("work/{id}", response=ProcessedWorkDetailResult)
@bound_subroutine_name("api")
def get_processed_work(request, id: int):
    return get_object_or_404(ProcessedWork, pk=id)


@process_api.get("edition/{id}", response=ProcessedEditionDetailResult)
@bound_subroutine_name("api")
def get_processed_edition(request, id: int):
    return get_object_or_404(ProcessedEdition, pk=id)


# listing endpoint


@process_api.get("", response=list[ProcessedRecordResult])
@paginate
@bound_subroutine_name("api")
def list_processed(request, filters: Query[ProcessedRecordsFilter], sort: ProcessedSort = "-id"):
    return UnifedProcessedRecords().list_all(filters.get_filter_expression()).order_by(sort, "-id")
