from django.db import models
from django.db.models import Q, QuerySet

from pipeline.common import ContributorRole

from .abstract_models import TimeStampedFieldsMixin
from .metadata import AuthorNationality, EditionLanguage

# core tables that make up our book catalog


class CatalogFieldsForMatching(models.Model):
    name_for_matching = models.CharField(max_length=200)
    year_for_matching = models.SmallIntegerField(null=True, blank=True)

    class Meta:
        abstract = True


# an actual published book
class CatalogEdition(TimeStampedFieldsMixin, CatalogFieldsForMatching):
    title = models.CharField(max_length=200)
    subtitle = models.CharField(max_length=200, null=True, blank=True)
    description = models.CharField(max_length=10_000, null=True, blank=True)
    year_published = models.SmallIntegerField(null=True, blank=True)
    pages = models.PositiveSmallIntegerField(null=True, blank=True)

    work = models.ForeignKey(
        "pipeline.CatalogWork",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="editions",
    )

    def add_lang(self, lang):
        EditionLanguage.objects.get_or_create(
            catalog_edition=self,
            lang=lang,
        )

    def add_langs(self, langs):
        for lang in langs:
            EditionLanguage.objects.get_or_create(
                catalog_edition=self,
                lang=lang,
            )

    def __str__(self):
        return f"{self.id} {self.title}"

    class Meta:
        verbose_name = "Catalog Edition"
        verbose_name_plural = "Catalog Editions"


# a piece of intellectual property
class CatalogWork(TimeStampedFieldsMixin, CatalogFieldsForMatching):
    title = models.CharField(max_length=200)
    description = models.CharField(max_length=10_000, null=True, blank=True)

    first_published_date = models.DateField(null=True, blank=True)
    first_published_year = models.SmallIntegerField(null=True, blank=True)
    first_published_century = models.SmallIntegerField(null=True, blank=True)

    def __str__(self):
        return f"{self.id} {self.title}"

    class Meta:
        verbose_name = "Catalog Work"
        verbose_name_plural = "Catalog Works"


class CatalogAuthorQuerySet(models.QuerySet):
    def match_any_name(self, name) -> QuerySet:
        return self.filter(
            Q(given_name__iexact=name)
            | Q(family_name__iexact=name)
            | Q(sort_name__iexact=name)
            | Q(print_name__iexact=name)
            | Q(name_for_matching=name)
        )


class CatalogAuthor(TimeStampedFieldsMixin, CatalogFieldsForMatching):
    given_name = models.CharField(max_length=200)  # first name
    family_name = models.CharField(max_length=200, null=True, blank=True)  # last name
    sort_name = models.CharField(max_length=200)  # last, first (normally)
    print_name = models.CharField(max_length=200)  # first last (normally)
    # note: if there's only one name, e.g. Homer, then it's the given name

    # try to get specific, but sometimes we can't
    birthday = models.DateField(null=True, blank=True)
    birthyear = models.SmallIntegerField(null=True, blank=True)
    deathday = models.DateField(null=True, blank=True)
    deathyear = models.SmallIntegerField(null=True, blank=True)
    # if nothing above is known, we still might know this
    century_active = models.CharField(max_length=10, null=True, blank=True)

    bio = models.CharField(max_length=10_000, null=True, blank=True)

    objects = CatalogAuthorQuerySet.as_manager()

    def save(self, **kwargs):
        if self.family_name:
            self.print_name = self.given_name + " " + self.family_name
            self.sort_name = self.family_name + ", " + self.given_name
        else:
            self.print_name = self.given_name
            self.sort_name = self.given_name

        super().save(**kwargs)

    def add_nationality(self, nation):
        AuthorNationality.objects.get_or_create(
            catalog_author=self,
            nation=nation,
        )

    def add_nationalities(self, nations):
        for nation in nations:
            AuthorNationality.objects.get_or_create(
                catalog_author=self,
                nation=nation,
            )

    def __str__(self):
        return f"{self.id} {self.print_name}"

    class Meta:
        verbose_name = "Catalog Author"
        verbose_name_plural = "Catalog Authors"


class WorkContributor(models.Model):
    catalog_work = models.ForeignKey(
        "pipeline.CatalogWork", on_delete=models.PROTECT, related_name="contributors"
    )
    catalog_author = models.ForeignKey(
        "pipeline.CatalogAuthor", on_delete=models.PROTECT, related_name="work_contributions"
    )
    role = models.CharField(max_length=50, choices=ContributorRole)
    sequence = models.SmallIntegerField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["catalog_work", "catalog_author", "role"],
                name="unique_work_contributor",
            )
        ]


class EditionContributor(models.Model):
    catalog_edition = models.ForeignKey(
        "pipeline.CatalogEdition", on_delete=models.PROTECT, related_name="contributors"
    )
    catalog_author = models.ForeignKey(
        "pipeline.CatalogAuthor", on_delete=models.PROTECT, related_name="edition_contributions"
    )
    role = models.CharField(max_length=50, choices=ContributorRole)
    sequence = models.SmallIntegerField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["catalog_edition", "catalog_author", "role"],
                name="unique_edition_contributor",
            )
        ]
