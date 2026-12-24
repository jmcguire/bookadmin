from django.db import models

from .abstract_models import TimeStampedFieldsMixin

# editorial overrides and mapping decisions


class DecisionAndOverridesMixin(models.Model):
    overrides = models.JSONField(default=dict)
    decision = models.JSONField()

    class Meta:
        abstract = True


class DecisionEdition(TimeStampedFieldsMixin, DecisionAndOverridesMixin):  # pyright: ignore[reportIncompatibleVariableOverride]
    catalog_record = models.OneToOneField(
        "pipeline.CatalogEdition",
        on_delete=models.CASCADE,
        primary_key=True,
        related_name="decision",
    )


class DecisionWork(TimeStampedFieldsMixin, DecisionAndOverridesMixin):  # pyright: ignore[reportIncompatibleVariableOverride]
    catalog_record = models.OneToOneField(
        "pipeline.CatalogWork",
        on_delete=models.PROTECT,
        primary_key=True,
        related_name="decision",
    )


class DecisionAuthor(TimeStampedFieldsMixin, DecisionAndOverridesMixin):  # pyright: ignore[reportIncompatibleVariableOverride]
    catalog_record = models.OneToOneField(
        "pipeline.CatalogAuthor",
        on_delete=models.PROTECT,
        primary_key=True,
        related_name="decision",
    )
