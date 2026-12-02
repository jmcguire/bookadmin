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

    class Meta:
        abstract = True


class ProcessedEdition(ProcessedBase):
    provenance_edition = models.OneToOneField(
        "books.ProvenanceEdition",
        primary_key=True,
        on_delete=models.PROTECT,
        related_name="processed",
    )

    def __str__(self):
        title = self.record_title[:50] + "..." if len(self.record_title) > 50 else self.record_title
        return f"{self.provenance_edition_id} → {title}"

    def get_isbns(self) -> list[str]:
        if "identifiers" in self.data:
            return self.data["identifiers"].get("isbn13", [])
        return []

    class Meta:
        verbose_name = "Processed Edition"
        verbose_name_plural = "Processed Editions"


class ProcessedWork(ProcessedBase):
    provenance_work = models.OneToOneField(
        "books.ProvenanceWork", primary_key=True, on_delete=models.PROTECT, related_name="processed"
    )

    def __str__(self):
        title = self.record_title[:50] + "..." if len(self.record_title) > 50 else self.record_title
        return f"{self.provenance_work_id} → {title}"

    class Meta:
        verbose_name = "Processed Work"
        verbose_name_plural = "Processed Works"


class ProcessedAuthor(ProcessedBase):
    provenance_author = models.OneToOneField(
        "books.ProvenanceAuthor",
        primary_key=True,
        on_delete=models.PROTECT,
        related_name="processed",
    )

    def __str__(self):
        return f"{self.provenance_author_id} → {self.record_title}"

    class Meta:
        verbose_name = "Processed Author"
        verbose_name_plural = "Processed Authors"


class ProcessedEditionToWorkMapping(models.Model):
    provenance_edition_external_id = models.CharField(max_length=100)
    provenance_work_external_id = models.CharField(max_length=100)

    processed_edition = models.ForeignKey(
        "books.ProcessedEdition", on_delete=models.PROTECT, null=True, blank=True
    )
    processed_work = models.ForeignKey(
        "books.ProcessedWork", on_delete=models.PROTECT, null=True, blank=True
    )
