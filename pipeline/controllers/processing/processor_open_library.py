import json

import structlog

from pipeline.common import ProvenanceRecordType
from pipeline.models import (
    ProvenanceRecord,
)

from .processor_base import ProcessorBase
from .processor_open_library_author import OpenLibraryAuthorProcessor
from .processor_open_library_base import OpenLibraryTypeProcessorBase
from .processor_open_library_edition import OpenLibraryEditionProcessor
from .processor_open_library_work import OpenLibraryWorkProcessor

logger = structlog.get_logger(__name__)


class OpenLibraryProcessor(ProcessorBase):
    def process(self, provenance_record: ProvenanceRecord) -> bool:
        json_data: dict
        try:
            json_data = json.loads(provenance_record.unprocessed_data)
        except json.JSONDecodeError:
            logger.error("invalid json in unprocessed_data")
            return False

        record_type: ProvenanceRecordType
        try:
            record_type = ProvenanceRecordType(provenance_record.record_type)
        except ValueError:
            logger.error(
                "unknown record_type for ProvenanceRecord",
                record_type=provenance_record.record_type,
            )
            return False

        processor: OpenLibraryTypeProcessorBase

        match record_type:
            case ProvenanceRecordType.AUTHOR:
                processor = OpenLibraryAuthorProcessor()
            case ProvenanceRecordType.EDITION:
                processor = OpenLibraryEditionProcessor()
            case ProvenanceRecordType.WORK:
                processor = OpenLibraryWorkProcessor()
            case _:
                logger.error(
                    "openlibrary is not set up to handle this type of record",
                    record_type=record_type,
                )
                return False

        return processor.process(provenance_record, json_data)
