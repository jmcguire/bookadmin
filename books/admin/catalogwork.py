from django.contrib import admin

from books.models import CatalogWork


@admin.register(CatalogWork)
class WorkAdmin(admin.ModelAdmin):
    # listing display

    list_display = [
        "id",
        "title",
        "author_name",
        "first_published_year",
    ]
    list_display_links = ["id", "title"]
    search_fields = ["title"]

    @admin.display(description="Author")
    def author_name(self, obj):
        return obj.author.sort_name

    # record display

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
    empty_value_display = ""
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
