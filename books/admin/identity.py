from django.contrib import admin

from books.models import AuthorIDs


@admin.register(AuthorIDs)
class AuthorIdsAdmin(admin.ModelAdmin):
    search_fields = ["external_id"]
    readonly_fields = [
        "external_id",
        "catalog_author",
    ]
