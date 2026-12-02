from abc import ABC, abstractmethod
from typing import ClassVar

from books.models import ProvenanceImport

from .results import FileImportStats


class FileImporter(ABC):
    imp: ClassVar[ProvenanceImport | None] = None

    @abstractmethod
    def __init__(self):
        pass

    @abstractmethod
    def load_file(self, filename: str) -> bool:
        pass

    @abstractmethod
    def import_contents(self) -> bool:
        pass

    @abstractmethod
    def file_stats(self) -> FileImportStats:
        pass
