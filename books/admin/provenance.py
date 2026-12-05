import json

from django.contrib import admin
from django.utils.html import format_html
from lxml import etree

from books.common import DataFormat
from books.models import ProvenanceImport, ProvenanceRecord


@admin.register(ProvenanceImport)
class ProvenanceImportAdmin(admin.ModelAdmin):
    search_fields = ["provider"]
    readonly_fields = ["provider", "imported_on", "filename", "pretty_results"]
    exclude = ["results"]

    @admin.display(description="Results")
    def pretty_results(self, obj):
        return format_html(
            "<pre style='white-space: pre-wrap'>{}</pre>",
            json.dumps(obj.results, indent=2, ensure_ascii=False),
        )


@admin.register(ProvenanceRecord)
class ProvenanceRecordAdmin(admin.ModelAdmin):
    search_fields = ["external_id"]
    readonly_fields = [
        "external_id",
        "revision",
        "provenance_import",
        "record_type",
        "data_format",
        "prety_data",
    ]
    exclude = ["unprocessed_data"]

    @admin.display(description="Unprocessed Data")
    def pretty_data(self, obj):
        match self.data_format:
            case DataFormat.JSON:
                return format_html(
                    "<pre style='white-space: pre-wrap'>{}</pre>",
                    json.dumps(obj.unprocessed_data, indent=2, ensure_ascii=False),
                )
            case DataFormat.XML:
                return format_html(
                    "<pre style='white-space: pre-wrap'>{}</pre>",
                    etree.tostring(
                        etree.fromstring(obj.unprocessed_data),
                        pretty_print=True,
                        encoding="unicode",
                    ),
                )
