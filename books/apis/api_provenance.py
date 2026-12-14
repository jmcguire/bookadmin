import structlog
from django.shortcuts import get_object_or_404
from ninja import NinjaAPI, Query
from ninja.pagination import paginate
from structlog.contextvars import bind_contextvars

from books.api_helpers.provenance_helpers import ProvenanceRecordsFilter, ProvenanceSort
from books.common import bound_subroutine_name
from books.controllers.processing.common import get_process_controller_by_imp
from books.models import ProvenanceRecord
from books.results.results_processed import ProcessingStats
from books.results.results_provenance import ProvenanceRecordDetailResult, ProvenanceRecordResult

logger = structlog.get_logger(__name__)

provenance_api = NinjaAPI()


@provenance_api.post("{id}:process", response=ProcessingStats)
@bound_subroutine_name("api")
def process_provenance_record(request, id: int):
    bind_contextvars(provenance_record_id=id)

    provenance_record = get_object_or_404(ProvenanceRecord, pk=id)
    imp = provenance_record.provenance_import
    processor = get_process_controller_by_imp(imp)

    return processor.from_single(provenance_record)


@provenance_api.get("{id}", response=ProvenanceRecordDetailResult)
@bound_subroutine_name("api")
def get_provenance_record(request, id: int):
    return get_object_or_404(ProvenanceRecord, pk=id)


@provenance_api.get("", response=list[ProvenanceRecordResult])
@paginate
@bound_subroutine_name("api")
def list_provenance_records(
    request, filters: Query[ProvenanceRecordsFilter], sort: ProvenanceSort = "-id"
):
    return ProvenanceRecord.objects.filter(filters.get_filter_expression()).order_by(sort, "-id")
