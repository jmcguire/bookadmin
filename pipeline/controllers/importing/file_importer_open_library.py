import csv
import json
from enum import IntEnum
from io import TextIOWrapper
from typing import BinaryIO

import structlog
from django.db import DatabaseError, transaction

from pipeline.common import DataFormat, FileProvider, ProvenanceRecordType
from pipeline.models import ProvenanceImport, ProvenanceRecord

from .file_importer import FileImporter

logger = structlog.get_logger(__name__)


class OpenLibraryColumns(IntEnum):
    TYPE = 0
    EXTERNAL_ID = 1
    REVISION = 2
    MODIFIED = 3
    JSON = 4


class FileImporterOpenLibrary(FileImporter):
    def __init__(self) -> None:
        super().__init__(FileProvider.OPENLIBRARY)

    def _load_file_contents(self, f: BinaryIO) -> list:
        reader = csv.reader(
            TextIOWrapper(f, encoding="utf-8", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE
        )

        return [
            {
                "type": r[OpenLibraryColumns.TYPE],
                "data": r[OpenLibraryColumns.JSON],
            }
            for r in reader
        ]

    def import_contents(self) -> bool:
        if not self.contents:
            return False

        try:
            with transaction.atomic():
                imp = ProvenanceImport.objects.create(
                    filename=str(self.filename), provider=self.provider.value
                )

                for lineno, content in enumerate(self.contents):
                    external_id: str
                    revision: int
                    try:
                        json_data = json.loads(content["data"])
                        external_id = json_data["key"]
                        revision = json_data["revision"]
                    except ValueError:
                        logger.warning("record has no key or no revision", line=lineno)
                        self.stats.failed += 1
                        continue

                    record_type: ProvenanceRecordType

                    match content["type"]:
                        case "/type/work":
                            record_type = ProvenanceRecordType.WORK
                        case "/type/edition":
                            record_type = ProvenanceRecordType.EDITION
                        case "/type/author":
                            record_type = ProvenanceRecordType.AUTHOR
                        case _:
                            logger.warning("unknown record type", type=content["type"], line=lineno)
                            self.stats.failed += 1
                            continue

                    if ProvenanceRecord.objects.filter(
                        external_id=external_id, revision=revision
                    ).exists():
                        self.stats.already_exists += 1
                        continue

                    ProvenanceRecord.objects.create(
                        external_id=external_id,
                        revision=revision,
                        provenance_import=imp,
                        record_type=record_type,
                        data_format=DataFormat.JSON,
                        unprocessed_data=content["data"],
                    )
                    self.stats.success += 1

                imp.results = self.file_stats().model_dump()
                imp.save()

                self.imp = imp

        except DatabaseError, ValueError:
            logger.exception("loading failed")
            return False

        return True
