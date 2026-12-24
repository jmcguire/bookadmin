from django.contrib import admin

from pipeline.models import CatalogEdition


@admin.register(CatalogEdition)
class EditionAdmin(admin.ModelAdmin):
    # listing display

    list_display = ["id", "title", "year_published", "work_name"]
    list_display_links = ["id", "title"]
    search_fields = ["title"]

    @admin.display(description="Work")
    def work_name(self, obj):
        return obj.work.title if obj.work else ""

    # record display

    readonly_fields = [
        "created_at",
        "updated_at",
        "description",
        "pages",
        "title",
        "year_published",
        "work",
        "name_for_matching",
        "year_for_matching",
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
                    "name_for_matching",
                    "year_for_matching",
                )
            },
        ),
        (
            "Optional",
            {
                "fields": (
                    "description",
                    "pages",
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
