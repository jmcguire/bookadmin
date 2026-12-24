from django.db import models


class ISBN(models.Model):
    # maybe later change this to allow different identifier types
    # like "type" and "value"
    # too complicated for our first pass
    isbn13 = models.CharField(max_length=200, primary_key=True)
    catalog_edition = models.ForeignKey(
        "catalog.CatalogEdition", on_delete=models.PROTECT, related_name="isbns"
    )

    class Meta:
        verbose_name = "ISBN"
        verbose_name_plural = "ISBNs"
