import structlog
from django.shortcuts import get_object_or_404
from ninja import NinjaAPI
from ninja.errors import HttpError
from structlog.contextvars import bind_contextvars

from books.common import FileProvider, bound_subroutine_name
from books.models import ProvenanceImport, ProvenanceRecord

from .processor import ProcessController
from .processor_base import get_processor_by_provider
from .results import ProcessingStats, UnprocessedRecords, UnprocessedStats
from .unprocessed_controller import UnprocessedController

process_api = NinjaAPI()
unprocessed_api = NinjaAPI()

logger = structlog.get_logger(__name__)


@process_api.get("stats", response=UnprocessedStats)
@bound_subroutine_name("api")
def processed_stats(request):
    unconverted_controller = UnprocessedController()
    return unconverted_controller.stats()


@unprocessed_api.get("import/{import_id}", response=UnprocessedRecords)
@bound_subroutine_name("api")
def list_unprocessed_from_import(request, import_id: int):
    unprocessed_controller = UnprocessedController()
    r = unprocessed_controller.list_from_import(import_id)
    if r is None:
        raise HttpError(404, "import not found")

    return r


@process_api.post("import/{import_id}", response=ProcessingStats)
@bound_subroutine_name("api")
def process_import(request, import_id: int):
    bind_contextvars(import_id=import_id)

    imp = get_object_or_404(ProvenanceImport, pk=import_id)
    processor = get_process_controller_by_imp(imp)

    return processor.from_imp(imp)


@process_api.post("single/{provenance_record_id}", response=ProcessingStats)
@bound_subroutine_name("api")
def process_single_record(request, provenance_record_id: int):
    bind_contextvars(provenance_record_id=provenance_record_id)

    provenance_record = get_object_or_404(ProvenanceRecord, pk=provenance_record_id)
    imp = provenance_record.provenance_import
    processor = get_process_controller_by_imp(imp)

    return processor.from_single(provenance_record)


# helper functions


def get_process_controller_by_imp(imp: ProvenanceImport) -> ProcessController:
    provider: FileProvider
    try:
        provider = FileProvider(imp.provider)
    except ValueError:
        logger.error(
            "unknown provider for import",
            import_id=imp.id,
            provider=imp.provider,
        )
        raise HttpError(400, "unknown provider for import")

    processor_type = get_processor_by_provider(provider)
    processor = ProcessController(processor_type)

    return processor
