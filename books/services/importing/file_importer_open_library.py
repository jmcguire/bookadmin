import csv
import gzip
import json
from enum import IntEnum
from pathlib import Path

import structlog
from django.conf import settings
from django.db import DatabaseError, transaction
from structlog.contextvars import bind_contextvars

from books.models import (
    ProvenanceAuthor,
    ProvenanceEdition,
    ProvenanceImport,
    ProvenanceWork,
)

from .file_importer import FileImporter
from .results import FileImportStats

logger = structlog.get_logger(__name__)


class OpenLibraryColumns(IntEnum):
    TYPE = 0
    EXTERNAL_ID = 1
    REVISION = 2
    MODIFIED = 3
    JSON = 4


class FileImporterOpenLibrary(FileImporter):
    def __init__(self) -> None:
        self.contents: list = []
        self.provider: str = "openlibrary"  # todo: enum
        self.stats = FileImportStats()
        self.filename: Path | None = None

        bind_contextvars(provider=self.provider)

    def load_file(self, provider: str, filename: str):
        directory = settings.DOWNLOAD_DIR.resolve()
        file: Path = (directory / provider / filename).resolve()

        if file.parent.parent != directory or not file.is_file():
            logger.error("file in wrong directory", file=file)
            return False

        self.stats.size = file.stat().st_size

        if file.suffix == ".gz":
            self.contents = self._load_zipped_file(file)
            if not self.contents:
                logger.error("zipped file could not be loaded or was empty", file=file)
                return False
        else:
            self.contents = self._load_unzipped_file(file)
            if not self.contents:
                logger.error("file could not be loaded or was empty", file=file)
                return False

        self.filename = file
        self.stats.lines = len(self.contents)
        return True

    def _load_unzipped_file(self, file: Path):
        contents = []
        with open(file, "rt", encoding="utf-8", newline="") as f:
            reader = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
            for r in reader:
                contents.append(
                    {
                        "type": r[OpenLibraryColumns.TYPE],
                        "data": json.loads(r[OpenLibraryColumns.JSON]),
                    }
                )

        return contents

    def _load_zipped_file(self, file: Path):
        contents = []
        with gzip.open(file, "rt", encoding="utf-8", newline="") as f:
            reader = csv.reader(f, delimiter="\t")
            for r in reader:
                contents.append(
                    {
                        "type": r[OpenLibraryColumns.TYPE],
                        "data": json.loads(r[OpenLibraryColumns.JSON]),
                    }
                )

        return contents

    def import_contents(self):
        if not self.contents:
            return False

        try:
            with transaction.atomic():
                imp = ProvenanceImport.objects.create(
                    filename=self.filename, provider="openlibrary"
                )

                for lineno, content in enumerate(self.contents):
                    if content["type"] == "/type/work":
                        ids = self.get_external_id_and_revision(content["data"])
                        if not ids:
                            self.stats.failed += 1
                        elif ProvenanceWork.objects.filter(
                            external_id=ids["external_id"], revision=ids["revision"]
                        ).exists():
                            self.stats.already_exists += 1
                        else:
                            self.stats.success += 1

                            ProvenanceWork.objects.create(
                                external_id=ids["external_id"],
                                revision=ids["revision"],
                                unprocessed_data=content["data"],
                                provenance_import=imp,
                            )

                    elif content["type"] == "/type/edition":
                        ids = self.get_external_id_and_revision(content["data"])
                        if not ids:
                            self.stats.failed += 1
                        elif ProvenanceEdition.objects.filter(
                            external_id=ids["external_id"], revision=ids["revision"]
                        ).exists():
                            self.stats.already_exists += 1
                        else:
                            self.stats.success += 1
                            ProvenanceEdition.objects.create(
                                external_id=ids["external_id"],
                                revision=ids["revision"],
                                unprocessed_data=content["data"],
                                provenance_import=imp,
                            )

                    elif content["type"] == "/type/author":
                        ids = self.get_external_id_and_revision(content["data"])
                        if not ids:
                            self.stats.failed += 1
                        elif ProvenanceAuthor.objects.filter(
                            external_id=ids["external_id"], revision=ids["revision"]
                        ).exists():
                            self.stats.already_exists += 1
                        else:
                            self.stats.success += 1
                            ProvenanceAuthor.objects.create(
                                external_id=ids["external_id"],
                                revision=ids["revision"],
                                unprocessed_data=content["data"],
                                provenance_import=imp,
                            )

                    else:
                        logger.warning("unknown record type", type=content["type"], line=lineno)
                        self.failed += 1

                imp.results = self.file_stats().model_dump()
                imp.save()

                self.imp = imp

        except DatabaseError, ValueError:
            logger.exception("loading failed")
            return False

        return True

    def file_stats(self):
        return self.stats

    def get_external_id_and_revision(self, data_json) -> dict | None:
        try:
            return {"external_id": data_json["key"], "revision": data_json["revision"]}
        except KeyError, IndexError, TypeError:
            return None
