from django.db import models

# various normalized information about books and authors


class AuthorNationality(models.Model):
    catalog_author = models.ForeignKey(
        "pipeline.CatalogAuthor",
        on_delete=models.PROTECT,
        related_name="nationalities",
    )
    nation = models.CharField(max_length=3)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["catalog_author", "nation"],
                name="unique_author_nationality",
            )
        ]


class EditionLanguage(models.Model):
    catalog_edition = models.ForeignKey(
        "pipeline.CatalogEdition",
        on_delete=models.PROTECT,
        related_name="langs",
    )
    lang = models.CharField(max_length=3)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["catalog_edition", "lang"],
                name="unique_edition_language",
            )
        ]
