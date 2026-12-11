from abc import ABC, abstractmethod

from books.models import ProcessedBase
from books.results.results_identity import IdentifyResult, IdentifyResults


class IdentityControllerBase[T: ProcessedBase](ABC):
    @abstractmethod
    def identify_all(self) -> IdentifyResults:
        pass

    @abstractmethod
    def identify_by_import(self, import_id: int) -> IdentifyResults:
        pass

    @abstractmethod
    def identify_single(self, process_record: T) -> IdentifyResult:
        pass
