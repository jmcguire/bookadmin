from ninja import Schema


class UnprocessedStats(Schema):
    provenance_records_count: int = 0
    processed_authors_count: int = 0
    processed_works_count: int = 0
    processed_editions_count: int = 0


class UnprocessedRecords(Schema):
    unprocessed_records: list[str] = []


class ProcessingStats(Schema):
    success: int = 0
    failure: int = 0
