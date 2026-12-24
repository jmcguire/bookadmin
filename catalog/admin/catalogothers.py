from django.contrib import admin

from catalog.models import EditionContributor, WorkContributor


@admin.register(WorkContributor)
class WorkContributorAdmin(admin.ModelAdmin):
    list_display = ["work", "author", "role"]
    readonly_fields = ["work", "author", "role", "sequence"]


@admin.register(EditionContributor)
class EditionContributorAdmin(admin.ModelAdmin):
    list_display = ["edition", "author", "role"]
    readonly_fields = ["edition", "author", "role", "sequence"]
