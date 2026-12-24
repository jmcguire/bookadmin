from django.contrib import admin

from pipeline.models import EditionContributor, WorkContributor


@admin.register(WorkContributor)
class WorkContributorAdmin(admin.ModelAdmin):
    list_display = ["catalog_work", "catalog_author", "role"]
    readonly_fields = ["catalog_work", "catalog_author", "role", "sequence"]


@admin.register(EditionContributor)
class EditionContributorAdmin(admin.ModelAdmin):
    list_display = ["catalog_edition", "catalog_author", "role"]
    readonly_fields = ["catalog_edition", "catalog_author", "role", "sequence"]
