import gzip
from abc import ABC, abstractmethod
from pathlib import Path
from typing import BinaryIO

import structlog
from django.conf import settings
from structlog.contextvars import bind_contextvars

from pipeline.common import FileProvider
from pipeline.models import ProvenanceImport
from pipeline.results.results_files import FileImportStats

logger = structlog.get_logger(__name__)


class FileImporter(ABC):
    def __init__(self, provider: FileProvider) -> None:
        self.contents: list = []
        self.provider: FileProvider = provider
        self.stats = FileImportStats()
        self.filename: Path | None = None
        self.imp: ProvenanceImport | None = None

        bind_contextvars(provider=self.provider)

    def load_file(self, provider: str, filename: str):
        directory = settings.DOWNLOAD_DIR.resolve()
        file: Path = (directory / provider / filename).resolve()

        if file.parent.parent != directory or not file.is_file():
            logger.error("file in wrong directory", file=file)
            return False

        self.stats.size = file.stat().st_size

        if file.suffix == ".gz":
            with gzip.open(file, "rb") as f:
                self.contents = self._load_file_contents(f)  # type: ignore

            if not self.contents:
                logger.error("zipped file could not be loaded or was empty", file=file)
                return False
        else:
            with open(file, "rb") as f:
                self.contents = self._load_file_contents(f)

            if not self.contents:
                logger.error("file could not be loaded or was empty", file=file)
                return False

        self.filename = file
        self.stats.lines = len(self.contents)
        return True

    @abstractmethod
    def _load_file_contents(self, f: BinaryIO) -> list:
        pass

    @abstractmethod
    def import_contents(self) -> bool:
        pass

    def file_stats(self) -> FileImportStats:
        return self.stats
