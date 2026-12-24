from django.contrib import admin

from pipeline.models import (
    ISBN,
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


@admin.register(ISBN)
class ISBNAdmin(admin.ModelAdmin):
    # listing display

    list_display = [
        "isbn13",
        "edition_title",
    ]
    list_display_links = ["isbn13"]
    search_fields = ["isbn13"]

    @admin.display(description="Edition")
    def edition_title(self, obj):
        return obj.catalog_edition.title

    # record display

    readonly_fields = [
        "isbn13",
        "catalog_edition",
    ]
