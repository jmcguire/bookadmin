from django.contrib import admin

from pipeline.models import CatalogAuthor


@admin.register(CatalogAuthor)
class AuthorAdmin(admin.ModelAdmin):
    # listing display

    list_display = ["id", "sort_name", "birthyear"]
    list_display_links = ["id", "sort_name"]
    search_fields = ["sort_name"]

    # record display

    readonly_fields = [
        "sort_name",
        "print_name",
        "created_at",
        "updated_at",
        "given_name",
        "family_name",
        "bio",
        "birthday",
        "birthyear",
        "deathday",
        "deathyear",
        "century_active",
        "name_for_matching",
        "year_for_matching",
    ]
    empty_value_display = ""
    fieldsets = (
        (
            None,
            {
                "fields": (
                    "given_name",
                    "family_name",
                    "bio",
                    "name_for_matching",
                    "year_for_matching",
                )
            },
        ),
        (
            "Dates",
            {
                "fields": (
                    "birthday",
                    "birthyear",
                    "deathday",
                    "deathyear",
                    "century_active",
                )
            },
        ),
        (
            "Resolved Names",
            {
                "fields": ("sort_name", "print_name"),
                "description": "Generated from given and family names",
            },
        ),
        (
            "Timestamp Metadata",
            {
                "fields": (
                    "created_at",
                    "updated_at",
                ),
            },
        ),
    )
