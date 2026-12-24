from django.contrib import admin

from pipeline.models import DecisionAuthor, DecisionEdition, DecisionWork


@admin.register(DecisionAuthor)
class DecisionAuthorAdmin(admin.ModelAdmin):
    # listing display

    list_display = ["catalog_record"]

    # record display

    readonly_fields = ["overrides", "decision", "catalog_record"]


@admin.register(DecisionEdition)
class DecisionEditionAdmin(admin.ModelAdmin):
    # listing display

    list_display = ["catalog_record"]

    # record display

    readonly_fields = ["overrides", "decision", "catalog_record"]


@admin.register(DecisionWork)
class DecisionWorkAdmin(admin.ModelAdmin):
    # listing display

    list_display = ["catalog_record"]

    # record display

    readonly_fields = ["overrides", "decision", "catalog_record"]
