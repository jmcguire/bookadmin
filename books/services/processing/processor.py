from books.models import ProvenanceImport, ProvenanceRecord
from books.services.processing.processor_base import ProcessorBase
from books.services.processing.results import ProcessingStats


class ProcessController:
    def __init__(self, processor: ProcessorBase):
        self.processor = processor

    def from_imp(self, imp: ProvenanceImport) -> ProcessingStats:
        stats = ProcessingStats()

        for provenance_record in imp.records.all():
            if self.processor.process(provenance_record):
                stats.success += 1
            else:
                stats.failure += 1

        return stats

    def from_single(self, provenance_record: ProvenanceRecord) -> ProcessingStats:
        stats = ProcessingStats()
        if self.processor.process(provenance_record):
            stats.success += 1
        else:
            stats.failure += 1
        return stats
