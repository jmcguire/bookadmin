from abc import ABC, abstractmethod

from books.models import ProcessedBase

from ...results.results_identity import IdentifyResult, IdentifyResults


class IdentityController[T: ProcessedBase](ABC):
    @abstractmethod
    def identify_all(self) -> IdentifyResults:
        pass

    @abstractmethod
    def identify_single(self, process_record: T) -> IdentifyResult:
        pass
