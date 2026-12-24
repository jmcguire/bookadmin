import json

from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html, format_html_join
from lxml import etree

from pipeline.common import DataFormat
from pipeline.models import ProvenanceImport, ProvenanceRecord


@admin.register(ProvenanceImport)
class ProvenanceImportAdmin(admin.ModelAdmin):
    search_fields = ["provider"]
    readonly_fields = ["provider", "imported_on", "filename", "pretty_results", "linked_records"]
    exclude = ["results"]

    @admin.display(description="Results")
    def pretty_results(self, obj):
        return format_html(
            "<pre style='white-space: pre-wrap'>{}</pre>",
            json.dumps(obj.results, indent=2, ensure_ascii=False),
        )

    @admin.display(description="Records")
    def linked_records(self, obj):
        return format_html(
            "<ul>{}</ul>",
            format_html_join(
                "",
                '<li><a href="{}">{}</a></li>',
                (
                    (
                        reverse("admin:pipeline_provenancerecord_change", args=[record.pk]),
                        str(record),
                    )
                    for record in obj.records.all()
                ),
            ),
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
        "pretty_data",
        "linked_processed_records",
    ]
    exclude = ["unprocessed_data"]

    @admin.display(description="Unprocessed Data")
    def pretty_data(self, obj):
        match obj.data_format:
            case DataFormat.JSON:
                return format_html(
                    '<pre style="white-space: pre-wrap;">{}</pre>',
                    json.dumps(json.loads(obj.unprocessed_data), indent=2, ensure_ascii=False),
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
            case _:
                return "unknown format"

    @admin.display(description="Processed Records")
    def linked_processed_records(self, obj):
        processed_types = [
            ("Authors", "admin:pipeline_processedauthor_change", obj.processed_authors),
            ("Editions", "admin:pipeline_processededition_change", obj.processed_editions),
            ("Works", "admin:pipeline_processedwork_change", obj.processed_works),
        ]

        return format_html_join(
            "",
            "<strong>{}</strong><ul>{}</ul>",
            (
                (
                    name,
                    format_html_join(
                        "",
                        '<li><a href="{}">{}</a></li>',
                        ((reverse(url, args=[record.pk]), str(record)) for record in manager.all()),
                    ),
                )
                for name, url, manager in processed_types
            ),
        )
