import structlog
from django.shortcuts import get_object_or_404
from ninja import NinjaAPI, Query
from ninja.errors import HttpError
from ninja.pagination import paginate

from books.api_helpers.processed_helpers import ProcessedRecordsFilter, ProcessedSort
from books.api_helpers.unifed_processed_records import UnifedProcessedRecords
from books.common import ProvenanceRecordType, bound_subroutine_name
from books.models import ProcessedAuthor, ProcessedEdition, ProcessedWork
from books.results.results_processed import (
    ProcessedAuthorDetailResult,
    ProcessedEditionDetailResult,
    ProcessedRecordResult,
    ProcessedWorkDetailResult,
)

logger = structlog.get_logger(__name__)

process_api = NinjaAPI()


@process_api.get("{type}/{id}:identify", response=None)
@bound_subroutine_name("api")
def identify_processed(request, type: ProvenanceRecordType, id: int):
    match type:
        case ProvenanceRecordType.AUTHOR:
            raise HttpError(400, "not implemented")
        case ProvenanceRecordType.WORK:
            raise HttpError(400, "not implemented")
        case ProvenanceRecordType.EDITION:
            raise HttpError(400, "not implemented")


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


@process_api.get("", response=list[ProcessedRecordResult])
@paginate
@bound_subroutine_name("api")
def list_processed(request, filters: Query[ProcessedRecordsFilter], sort: ProcessedSort = "-id"):
    return UnifedProcessedRecords().list_all(filters.get_filter_expression()).order_by(sort, "-id")
