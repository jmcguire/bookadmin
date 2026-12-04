import structlog

from books.models import ProcessedEdition, ProvenanceEdition
from books.models.processed_data_schemas import ProcessedEditionData

from .processor_base import ProcessCatalogType, ProcessorFactory

logger = structlog.get_logger(__name__)


class OnixProcessorFactory(ProcessorFactory):
    def __init__(self):
        pass

    def create_author_processor(self) -> ProcessCatalogType:
        return OnixAuthorProcessor()

    def create_edition_processor(self) -> ProcessCatalogType:
        return OnixEditionProcessor()

    def create_work_processor(self) -> ProcessCatalogType:
        return OnixWorkProcessor()


class OnixEditionProcessor(ProcessCatalogType):
    def __init__(self):
        pass

    def process(self, id: int) -> bool:
        provenance = ProvenanceEdition.objects.get(pk=id)
        if not provenance:
            logger.warning("edition provenance not found", id=id)
            return False

        if not "xml" not in provenance.unprocessed_data:
            logger.warning("xml data wasn't stored correctly", id=id)
            return False

        data = self.convert(provenance.unprocessed_data["xml"])
        if not data:
            logger.warning("unable to convert edition provenance data", id=id)
            return False

        ProcessedEdition.objects.update_or_create(
            provenance_edition=provenance,
            defaults={"data": data.model_dump(), "record_title": data.title},
        )

        return True

    def convert(self, edition_json: dict) -> ProcessedEditionData | None:
        return None


# onix doesn't do author or work records


class OnixAuthorProcessor(ProcessCatalogType):
    def __init__(self):
        pass

    def process(self, id: int) -> bool:
        logger.warning("onix doesn't do author records", id=id)
        return False


class OnixWorkProcessor(ProcessCatalogType):
    def __init__(self):
        pass

    def process(self, id: int) -> bool:
        logger.warning("onix doesn't do work records", id=id)
        return False
