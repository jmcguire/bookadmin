import json

from django.db import models
from lxml import etree

from pipeline.common import DataFormat, FileProvider, ProvenanceRecordType

# incoming data from various services
# this is flat data import with no translation or understanding from our side
# (that part happens in the convert models)


# often a bunch of import records come from a single batch
class ProvenanceImport(models.Model):
    provider = models.CharField(max_length=50, choices=FileProvider)
    imported_on = models.DateTimeField(auto_now_add=True)
    filename = models.CharField(max_length=200)
    results = models.JSONField(null=True, blank=True)

    def __str__(self):
        return f"{self.id} {self.relative_filename()} "
        # {self.imported_on.strftime('%Y-%m-%d %H:%M:%S')}

    def final_filename(self) -> str:
        i = self.filename.rfind("/")
        if i == -1:
            return ""
        return self.filename[i + 1 :]

    def relative_filename(self) -> str:
        return self.provider + "/" + self.final_filename()

    def stats(self):
        return {
            "records": self.records.count(),
        }

    def is_processed(self) -> str:
        # todo
        return "not implemented"

    def is_identified(self) -> str:
        # todo
        return "not implemented"

    class Meta:
        verbose_name = "Provenance Import"
        verbose_name_plural = "Provenance Imports"


class ProvenanceQuerySet(models.QuerySet):
    def unprocessed_external_ids(self) -> list[str]:
        return list(self.filter(processed__isnull=True).values_list("external_id", flat=True))

    def ids_by_import(self, import_id: int) -> list[str]:
        return list(self.filter(provenance_import_id=import_id).values_list("id", flat=True))

    def ids(self) -> list[str]:
        return list(self.values_list("id", flat=True))


class ProvenanceRecord(models.Model):
    external_id = models.CharField(max_length=50)
    # revision is only a openlibrary concept, but it's useful enough to keep in the core table
    revision = models.CharField(max_length=10, null=True, blank=True)
    record_type = models.CharField(max_length=50, choices=ProvenanceRecordType)
    unprocessed_data = models.TextField()
    data_format = models.CharField(max_length=50, choices=DataFormat)

    provenance_import = models.ForeignKey(
        "ProvenanceImport",
        on_delete=models.PROTECT,
        related_name="records",
    )

    objects = ProvenanceQuerySet.as_manager()

    def __str__(self):
        return f"{self.id} {self.external_id} {self.revision}"

    def deserialize_data(self):
        match self.data_format:
            case DataFormat.JSON:
                return json.loads(self.unprocessed_data)
            case DataFormat.XML:
                return etree.from_string(self.unprocessed_data)

    def is_processed(self) -> bool:
        return (
            self.processed_author.exists()
            or self.processed_work.exists()
            or self.processed_edition.exists()
        )

    class Meta:
        verbose_name = "Provenance Record"
        verbose_name_plural = "Provenance Records"
