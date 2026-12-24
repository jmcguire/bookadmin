from django.contrib import admin

from pipeline.models import AuthorNationality, EditionLanguage


@admin.register(AuthorNationality)
class AuthorNationalityAdmin(admin.ModelAdmin):
    list_display = ["catalog_author", "nation"]
    readonly_fields = ["catalog_author", "nation"]


@admin.register(EditionLanguage)
class EditionLanguageAdmin(admin.ModelAdmin):
    list_display = ["catalog_edition", "lang"]
    readonly_fields = ["catalog_edition", "lang"]
