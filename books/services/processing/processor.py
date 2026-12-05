from books.models import ProvenanceRecord
from books.services.processing.processor_base import ProcessorBase
from books.services.processing.results import ProcessingStats


class ProcessController:
    def __init__(self, processor: ProcessorBase):
        self.processor = processor

    def from_imp(self, import_id: int) -> ProcessingStats:
        stats = ProcessingStats()

        for id in ProvenanceRecord.objects.ids_by_import(import_id):
            if self.processor.process(int(id)):
                stats.success += 1
            else:
                stats.failure += 1

        return stats

    def from_single(self, provenance_record_id: int) -> ProcessingStats:
        stats = ProcessingStats()
        if self.processor.process(provenance_record_id):
            stats.success += 1
        else:
            stats.failure += 1
        return stats
