from django.contrib import admin

from books.models import CatalogEdition


@admin.register(CatalogEdition)
class EditionAdmin(admin.ModelAdmin):
    # listing display

    list_display = ["id", "title", "year_published", "work_name"]
    list_display_links = ["id", "title"]
    search_fields = ["title"]

    @admin.display(description="Work")
    def work_name(self, obj):
        return obj.work.title

    # record display

    readonly_fields = [
        "created_at",
        "updated_at",
        "description",
        "translator",
        "introduction_by",
        "default_cover",
        "publisher",
        "pages",
        "language",
        "title",
        "year_published",
    ]
    empty_value_display = ""
    fieldsets = (
        (
            None,
            {
                "fields": (
                    "title",
                    "work",
                    "year_published",
                )
            },
        ),
        (
            "Optional",
            {
                "fields": (
                    "description",
                    "translator",
                    "introduction_by",
                    "default_cover",
                    "publisher",
                    "pages",
                    "language",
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
