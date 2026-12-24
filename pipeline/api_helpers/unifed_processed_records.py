from django.db.models import F, Q, Value
from django.db.models.lookups import IsNull

from pipeline.models import ProcessedAuthor, ProcessedEdition, ProcessedWork


class UnifedProcessedRecords:
    def __init__(self):
        pass

    def list_all(self, filters: Q | None = None):
        if filters is None:
            filters = Q()

        fields = (
            "id",
            "record_title",
            "type",
            "provenance_record_id",
            "is_identified",
        )
        aliases = {
            "provenance_external_id": F("provenance_record__external_id"),
            "import_id": F("provenance_record__provenance_import_id"),
        }

        authors = (
            ProcessedAuthor.objects.annotate(
                type=Value("author"),
                catalog_id=F("identity__catalog_author_id"),
                is_identified=IsNull(F("identity"), False),
            )
            .filter(filters)
            .values(*fields, **aliases)
        )
        works = (
            ProcessedWork.objects.annotate(
                type=Value("work"),
                catalog_id=F("identity__catalog_work_id"),
                is_identified=IsNull(F("identity"), False),
            )
            .filter(filters)
            .values(*fields, **aliases)
        )
        editions = (
            ProcessedEdition.objects.annotate(
                type=Value("edition"),
                catalog_id=F("identity__catalog_edition_id"),
                is_identified=IsNull(F("identity"), False),
            )
            .filter(filters)
            .values(*fields, **aliases)
        )

        records = authors.union(works, editions, all=True)

        return records
