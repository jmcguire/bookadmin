from django.contrib import admin

from books.models import CatalogWork


@admin.register(CatalogWork)
class WorkAdmin(admin.ModelAdmin):
    # listing display

    list_display = [
        "id",
        "title",
        "first_published_year",
    ]
    list_display_links = ["id", "title"]
    search_fields = ["title"]

    # record display

    readonly_fields = [
        "title",
        "author",
        "description",
        "first_published_date",
        "first_published_year",
        "first_published_century",
        "created_at",
        "updated_at",
    ]
    empty_value_display = ""
    fieldsets = (
        (
            None,
            {
                "fields": (
                    "title",
                    "author",
                    "description",
                )
            },
        ),
        (
            "Published Dates",
            {
                "fields": (
                    "first_published_date",
                    "first_published_year",
                    "first_published_century",
                )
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
