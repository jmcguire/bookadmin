from django.db import models

# processed data
# data from provenance is processed into the fields we understand and need
# record title is a denormalized piece of data, just to give a human-readable title for our admin page

# todo
# make the data JSON fields validate against a schema
# something like my own custom field,
# datafield = SchemaJSONField[T: ProcessedCatalogType](schema: T)


class ProcessedBase(models.Model):
    data = models.JSONField()
    record_title = models.CharField(max_length=200)

    provenance_record = models.ForeignKey(
        "pipeline.ProvenanceRecord",
        on_delete=models.PROTECT,
    )

    class Meta:
        abstract = True


class ProcessedEdition(ProcessedBase):
    provenance_record = models.ForeignKey(
        "pipeline.ProvenanceRecord",
        on_delete=models.PROTECT,
        related_name="processed_edition",
    )

    def __str__(self):
        title = self.record_title[:50] + "..." if len(self.record_title) > 50 else self.record_title
        return f"{self.id} {title}"

    def get_isbns(self) -> list[str]:
        if "identifiers" in self.data:
            return self.data["identifiers"].get("isbn13", [])
        return []

    class Meta:
        verbose_name = "Processed Edition"
        verbose_name_plural = "Processed Editions"


class ProcessedWork(ProcessedBase):
    provenance_record = models.ForeignKey(
        "pipeline.ProvenanceRecord",
        on_delete=models.PROTECT,
        related_name="processed_work",
    )

    def __str__(self):
        title = self.record_title[:50] + "..." if len(self.record_title) > 50 else self.record_title
        return f"{self.id} {title}"

    class Meta:
        verbose_name = "Processed Work"
        verbose_name_plural = "Processed Works"


class ProcessedAuthor(ProcessedBase):
    provenance_record = models.ForeignKey(
        "pipeline.ProvenanceRecord",
        on_delete=models.PROTECT,
        related_name="processed_author",
    )

    def __str__(self):
        return f"{self.id} {self.record_title}"

    class Meta:
        verbose_name = "Processed Author"
        verbose_name_plural = "Processed Authors"


class ExternalIDtoProcessAuthor(models.Model):
    external_id = models.CharField(max_length=200, primary_key=True)
    processed_author = models.ForeignKey(
        "pipeline.ProcessedAuthor",
        on_delete=models.PROTECT,
        related_name="source_ids",
    )

    def __str__(self):
        return f"{self.external_id} → {self.processed_author}"

    class Meta:
        verbose_name = "External Author ID → Processed Author"
        verbose_name_plural = "External Author IDs → Processed Authors"
