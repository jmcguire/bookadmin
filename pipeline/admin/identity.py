from django.contrib import admin

from pipeline.models import (
    IdentityMappingAuthor,
    IdentityMappingEdition,
    IdentityMappingWork,
)


@admin.register(IdentityMappingEdition)
class IdentityMappingEditionAdmin(admin.ModelAdmin):
    # listing display

    list_display = [
        "processed_edition",
        "catalog_edition",
        "manual_override",
    ]
    search_fields = ["processed_edition"]

    # record display

    readonly_fields = ["processed_edition", "catalog_edition", "manual_override"]


@admin.register(IdentityMappingAuthor)
class IdentityMappingAuthorAdmin(admin.ModelAdmin):
    # listing display

    list_display = [
        "processed_author",
        "catalog_author",
        "manual_override",
    ]
    search_fields = ["processed_author"]

    # record display

    readonly_fields = ["processed_author", "catalog_author", "manual_override"]


@admin.register(IdentityMappingWork)
class IdentityMappingWorkAdmin(admin.ModelAdmin):
    # listing display

    list_display = [
        "processed_work",
        "catalog_work",
        "manual_override",
    ]
    search_fields = ["processed_work"]

    # record display

    readonly_fields = ["processed_work", "catalog_work", "manual_override"]
