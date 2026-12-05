from abc import ABC, abstractmethod

import structlog

from books.common import FileProvider

logger = structlog.get_logger(__name__)


def get_processor_factory_by_provider(provider: str) -> ProcessorFactory | None:
    match provider:
        case FileProvider.openlibrary:
            from .processor_open_library import OpenLibraryProcessorFactory

            return OpenLibraryProcessorFactory()
        case FileProvider.onix:
            from .processor_onix import OnixProcessorFactory

            return OnixProcessorFactory()
        case _:
            return None


class ProcessorFactory(ABC):
    def __init__(self):
        pass

    @abstractmethod
    def create_author_processor(self) -> ProcessCatalogType:
        pass

    @abstractmethod
    def create_edition_processor(self) -> ProcessCatalogType:
        pass

    @abstractmethod
    def create_work_processor(self) -> ProcessCatalogType:
        pass

    @abstractmethod
    def create_whole_processor(self) -> ProcessCatalogType:
        pass


# from the GoF standpoint, this is a strategy, but i like calling them processors, given my domain
class ProcessCatalogType(ABC):
    @abstractmethod
    def process(self, id: int) -> bool:
        pass


class NullProcessor(ProcessCatalogType):
    def __init__(self):
        pass

    def process(self, id: int) -> bool:
        logger.error("this processor type does not exist")
        return False
