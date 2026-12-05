import structlog
from django.shortcuts import get_object_or_404
from ninja import NinjaAPI
from ninja.errors import HttpError

from books.common import CatalogType, bound_subroutine_name
from books.models import ProvenanceAuthor, ProvenanceEdition, ProvenanceImport, ProvenanceWork
from books.models.provenance import ProvenanceBase

from .processor import Processor
from .processor_base import get_processor_factory_by_provider
from .results import ProcessingStats, UnprocessedFromImport, UnprocessedRecords, UnprocessedStats
from .unprocessed_controller import UnprocessedController

process_api = NinjaAPI()
unprocessed_api = NinjaAPI()

logger = structlog.get_logger(__name__)


@process_api.get("stats", response=UnprocessedStats)
@bound_subroutine_name("api")
def processed_stats(request):
    unconverted_controller = UnprocessedController()
    return unconverted_controller.stats()


@unprocessed_api.get("import/{import_id}", response=UnprocessedFromImport)
@bound_subroutine_name("api")
def list_unprocessed_from_import(request, import_id: int):
    unprocessed_controller = UnprocessedController()
    r = unprocessed_controller.list_all_from_import(import_id)
    if r is None:
        raise HttpError(404, "import not found")

    return r


@unprocessed_api.get("import/all/type/{catalogtype}", response=UnprocessedRecords)
@bound_subroutine_name("api")
def list_unprocessed_type(request, catalogtype: CatalogType):
    unprocessed_controller = UnprocessedController()
    records: list[str]
    match catalogtype:
        case CatalogType.AUTHOR:
            records = unprocessed_controller.list_authors()
        case CatalogType.WORK:
            records = unprocessed_controller.list_works()
        case CatalogType.EDITION:
            records = unprocessed_controller.list_editions()

    return UnprocessedRecords(unprocessed_records=records)


@unprocessed_api.get("import/{import_id}/type/{catalogtype}", response=UnprocessedRecords)
@bound_subroutine_name("api")
def list_unprocessed_type_from_import(request, import_id: int, catalogtype: CatalogType):
    unprocessed_controller = UnprocessedController()
    records = None
    match catalogtype:
        case CatalogType.AUTHOR:
            records = unprocessed_controller.list_authors_by_import(import_id)
        case CatalogType.WORK:
            records = unprocessed_controller.list_works_by_import(import_id)
        case CatalogType.EDITION:
            records = unprocessed_controller.list_editions_by_import(import_id)

    if records is None:
        raise HttpError(404, "import not found")

    return UnprocessedRecords(unprocessed_records=records)


@process_api.post("import/{import_id}", response=ProcessingStats)
@bound_subroutine_name("api")
def process_import(request, import_id: int):
    imp = get_object_or_404(ProvenanceImport, pk=import_id)
    processor_factory = get_processor_factory_by_provider(imp.provider)

    if processor_factory is None:
        logger.error("unknown provider for import", import_id=import_id, provider=imp.provider)
        raise HttpError(400, "unknown provider for import")

    processor = Processor(processor_factory)

    return processor.from_imp(import_id)


@process_api.post("{catalogtype}/{id}", response=ProcessingStats)
@bound_subroutine_name("api")
def process_single_record(request, catalogtype: CatalogType, id: int):
    provenance_model: type[ProvenanceBase]

    match catalogtype:
        case CatalogType.AUTHOR:
            provenance_model = ProvenanceAuthor
        case CatalogType.EDITION:
            provenance_model = ProvenanceEdition
        case CatalogType.WORK:
            provenance_model = ProvenanceWork

    provenance_object = get_object_or_404(provenance_model, pk=id)
    imp = provenance_object.provenance_import
    processor_factory = get_processor_factory_by_provider(imp.provider)

    if processor_factory is None:
        logger.error("unknown provider for import", import_id=imp.id, provider=imp.provider)
        raise HttpError(400, "unknown provider for import")

    processor = Processor(processor_factory)

    return processor.from_single(catalogtype, id)
