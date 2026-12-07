from abc import ABC, abstractmethod

import structlog

from books.common import FileProvider
from books.models import ProvenanceRecord

logger = structlog.get_logger(__name__)


def get_processor_by_provider(provider: FileProvider) -> ProcessorBase:
    match provider:
        case FileProvider.OPENLIBRARY:
            from .processor_open_library import OpenLibraryProcessor

            return OpenLibraryProcessor()
        case FileProvider.ONIX:
            from .processor_onix import OnixProcessor

            return OnixProcessor()


class ProcessorBase(ABC):
    def __init__(self):
        pass

    @abstractmethod
    def process(self, provenance_record: ProvenanceRecord) -> bool:
        pass
