from pipeline.models import (
    ProcessedAuthor,
    ProcessedEdition,
    ProcessedWork,
    ProvenanceImport,
    ProvenanceRecord,
)
from pipeline.results.results_processed import UnprocessedRecords, UnprocessedStats


class UnprocessedController:
    def __init__(self):
        pass

    def stats(self) -> UnprocessedStats:
        stats = UnprocessedStats()

        stats.provenance_records_count = ProvenanceRecord.objects.count()

        stats.processed_authors_count = ProcessedAuthor.objects.count()
        stats.processed_works_count = ProcessedWork.objects.count()
        stats.processed_editions_count = ProcessedEdition.objects.count()

        return stats

    def list_from_import(self, import_id: int) -> UnprocessedRecords | None:
        imp = ProvenanceImport.objects.get(pk=import_id)
        if not imp:
            return None

        unprocessed = UnprocessedRecords()
        unprocessed.unprocessed_records = list(imp.records.unprocessed_external_ids())

        return unprocessed
