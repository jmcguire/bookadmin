import structlog
from django.shortcuts import get_object_or_404
from ninja import NinjaAPI
from ninja.errors import HttpError
from structlog.contextvars import bind_contextvars

from books.common import bound_subroutine_name
from books.controllers.processing.common import get_process_controller_by_imp
from books.controllers.processing.unprocessed_controller import UnprocessedController
from books.models import ProvenanceRecord
from books.results.results_processed import ProcessingStats, UnprocessedRecords, UnprocessedStats
from books.results.results_provenance import ProvenanceRecordResult

logger = structlog.get_logger(__name__)

provenance_api = NinjaAPI()


@provenance_api.post("unprocessed:process", response=ProcessingStats)
@bound_subroutine_name("api")
def process_all_unprocessed(request):
    pass


@provenance_api.post("import/{id}:unprocessed", response=UnprocessedRecords)
@bound_subroutine_name("api")
def process_all_unprocessed_from_import(request, import_id: int):
    unprocessed_controller = UnprocessedController()
    r = unprocessed_controller.list_from_import(import_id)
    if r is None:
        raise HttpError(404, "import not found")

    return r


@provenance_api.get("import/{id}", response=UnprocessedRecords)
@bound_subroutine_name("api")
def list_unprocessed_from_import(request, import_id: int):
    unprocessed_controller = UnprocessedController()
    r = unprocessed_controller.list_from_import(import_id)
    if r is None:
        raise HttpError(404, "import not found")

    return r


@provenance_api.get("unprocessed", response=list[ProvenanceRecordResult])
@bound_subroutine_name("api")
def get_unprocessed_provenance_records(request):
    pass


@provenance_api.post("{id}:process", response=ProcessingStats)
@bound_subroutine_name("api")
def process_provenance_record(request, id: int):
    bind_contextvars(provenance_record_id=id)

    provenance_record = get_object_or_404(ProvenanceRecord, pk=id)
    imp = provenance_record.provenance_import
    processor = get_process_controller_by_imp(imp)

    return processor.from_single(provenance_record)


@provenance_api.get("{id}", response=ProvenanceRecordResult)
@bound_subroutine_name("api")
def get_provenance_record(request, id: int):
    imp = get_object_or_404(ProvenanceRecord, pk=id)
    return imp


@provenance_api.get("", response=list[ProvenanceRecordResult])
@bound_subroutine_name("api")
def get_provenance_records(request):
    return ProvenanceRecord.objects.all()
