import traceback

from django.db import DatabaseError
from django.db.models import Q
from django.db.models.functions import Length
from ninja import Schema

from books.models import (
    AuthorIDs,
    CatalogEdition,
    IdentityMappingEditionProcessedToCatalog,
    ProcessedEdition,
)

from .identity_controller import IdentityController
from .results import IdentifyResult, IdentifyResults


class ISBNFoundMissing(Schema):
    found: int = 0
    missing: int = 0


class EditionController(IdentityController[ProcessedEdition]):
    def __init__(self):
        pass

    def fill_in_isbn_table(self) -> ISBNFoundMissing:
        editions = ProcessedEdition.objects.all()
        isbn = []
        results = ISBNFoundMissing()
        for edition in editions:
            ids = []
            try:
                ids = edition.data["identifiers"]["isbn_13"]
            except ValueError:
                results.missing += 1
                continue
            results.found += 1
            isbn.extend(ids)

        return results

    def identify_all(self) -> IdentifyResults:
        results = IdentifyResults()

        for process_edition in ProcessedEdition.objects.all():
            try:
                result = self.identify_single(process_edition)
                field: str = result.name
                setattr(results, field, getattr(results, field, 0) + 1)
            except ValueError, AuthorIDs.DoesNotExist, DatabaseError:
                traceback.print_exc()
                results.error += 1

        return results

    def identify_single(self, process_record: ProcessedEdition) -> IdentifyResult:
        return IdentifyResult.error
