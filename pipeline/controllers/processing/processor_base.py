from abc import ABC, abstractmethod

from pipeline.models import ProvenanceRecord


class ProcessorBase(ABC):
    def __init__(self):
        pass

    @abstractmethod
    def process(self, provenance_record: ProvenanceRecord) -> bool:
        pass
