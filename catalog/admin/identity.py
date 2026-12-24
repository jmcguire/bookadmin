from django.contrib import admin

from catalog.models import (
    ISBN,
)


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
