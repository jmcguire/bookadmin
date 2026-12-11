from django.db.models import F, Value

from books.models import ProcessedAuthor, ProcessedEdition, ProcessedWork


class UnifedProcessedRecords:
    def __init__(self):
        pass

    def get_all(self):
        fields = (
            "id",
            "record_title",
            "type",
            "provenance_record_id",
        )
        aliases = {
            "provenance_external_id": F("provenance_record__external_id"),
            "import_id": F("provenance_record__provenance_import_id"),
        }

        authors = ProcessedAuthor.objects.annotate(type=Value("author")).values(*fields, **aliases)
        works = ProcessedWork.objects.annotate(type=Value("work")).values(*fields, **aliases)
        editions = ProcessedEdition.objects.annotate(type=Value("edition")).values(
            *fields, **aliases
        )

        records = authors.union(works, editions, all=True)

        return records
