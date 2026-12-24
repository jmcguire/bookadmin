from abc import ABC, abstractmethod

from pipeline.models import (
    ProvenanceRecord,
)


class OpenLibraryTypeProcessorBase(ABC):
    def __init__(self):
        pass

    @abstractmethod
    def process(self, record: ProvenanceRecord, json_data: dict) -> bool:
        pass
