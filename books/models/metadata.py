from django.db import models

# various normalized information about books and authors


# replace with a Field.choices
class AuthorNationality(models.Model):
    catalog_author = models.ForeignKey(
        "books.CatalogAuthor",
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
