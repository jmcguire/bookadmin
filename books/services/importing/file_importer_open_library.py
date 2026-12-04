import csv
import json
from enum import IntEnum
from io import TextIOWrapper
from typing import BinaryIO

import structlog
from django.db import DatabaseError, models, transaction

from books.common import FileProvider
from books.models import (
    ProvenanceAuthor,
    ProvenanceEdition,
    ProvenanceImport,
    ProvenanceWork,
)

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
        super().__init__(FileProvider.openlibrary)

    def _load_file_contents(self, f: BinaryIO) -> list:
        reader = csv.reader(
            TextIOWrapper(f, encoding="utf-8", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE
        )

        return [
            {
                "type": r[OpenLibraryColumns.TYPE],
                "data": json.loads(r[OpenLibraryColumns.JSON]),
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
                    external_id = content["data"].get("key", None)
                    revision = content["data"].get("revision", None)

                    if not external_id or not revision:
                        logger.warning("cant find key or revision", line=lineno)
                        self.stats.failed += 1
                        continue

                    category_model: type[models.Model]

                    match content["type"]:
                        case "/type/work":
                            category_model = ProvenanceWork
                        case "/type/edition":
                            category_model = ProvenanceEdition
                        case "/type/author":
                            category_model = ProvenanceAuthor
                        case _:
                            logger.warning("unknown record type", type=content["type"], line=lineno)
                            self.stats.failed += 1
                            continue

                    if category_model.objects.filter(
                        external_id=external_id, revision=revision
                    ).exists():
                        self.stats.already_exists += 1
                        continue

                    category_model.objects.create(
                        external_id=external_id,
                        revision=revision,
                        unprocessed_data=content["data"],
                        provenance_import=imp,
                    )
                    self.stats.success += 1

                imp.results = self.file_stats().model_dump()
                imp.save()

                self.imp = imp

        except DatabaseError, ValueError:
            logger.exception("loading failed")
            return False

        return True

    def _get_external_id_and_revision(self, data_json) -> dict | None:
        try:
            return {"external_id": data_json["key"], "revision": data_json["revision"]}
        except KeyError, IndexError, TypeError:
            return None
