import structlog
from ninja import Schema
from ninja.errors import HttpError

from books.common import FileProvider
from books.controllers.processing.processor import ProcessController
from books.controllers.processing.processor_base import get_processor_by_provider
from books.models import ProvenanceImport

logger = structlog.get_logger(__name__)


class ThreeDates(Schema):
    thedate: str | None = None
    year: int | None = None
    century: int | None = None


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
