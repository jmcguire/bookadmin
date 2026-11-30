from django.contrib import admin

from books.models import CatalogWork


@admin.register(CatalogWork)
class WorkAdmin(admin.ModelAdmin):
    search_fields = ["title"]
    readonly_fields = [
        "title",
        "author",
        "description",
        "language",
        "first_published_date",
        "first_published_year",
        "first_published_century",
        "default_cover",
        "created_at",
        "updated_at",
    ]
    empty_value_display = "(not generated yet)"
    fieldsets = (
        (
            None,
            {
                "fields": (
                    "title",
                    "author",
                    "description",
                    "language",
                    "first_published_date",
                    "first_published_year",
                    "first_published_century",
                    "default_cover",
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
