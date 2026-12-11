from typing import Annotated, Literal

from ninja import ModelSchema, Schema
from pydantic import Field

from books.common import CatalogRecordType
from books.models import ProcessedAuthor, ProcessedEdition, ProcessedWork


class UnprocessedStats(Schema):
    provenance_records_count: int = 0
    processed_authors_count: int = 0
    processed_works_count: int = 0
    processed_editions_count: int = 0


class UnprocessedRecords(Schema):
    unprocessed_records: list[str] = []


class ProcessingStats(Schema):
    success: int = 0
    failure: int = 0


PROCESSED_FIELDS = ["id", "data", "record_title", "provenance_record"]


class ProcessedAuthorResult(ModelSchema):
    type: Literal[CatalogRecordType.AUTHOR] = CatalogRecordType.AUTHOR

    class Meta:
        model = ProcessedAuthor
        fields = PROCESSED_FIELDS


class ProcessedWorkResult(ModelSchema):
    type: Literal[CatalogRecordType.WORK] = CatalogRecordType.WORK

    class Meta:
        model = ProcessedWork
        fields = PROCESSED_FIELDS


class ProcessedEditionResult(ModelSchema):
    type: Literal[CatalogRecordType.EDITION] = CatalogRecordType.EDITION

    class Meta:
        model = ProcessedEdition
        fields = PROCESSED_FIELDS


type ProcessedResult = Annotated[
    ProcessedAuthorResult | ProcessedWorkResult | ProcessedEditionResult,
    Field(discriminator="type"),
]
