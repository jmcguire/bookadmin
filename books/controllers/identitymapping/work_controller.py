from difflib import SequenceMatcher

import structlog
from django.db import DatabaseError
from django.db.models import F, Q, Value
from django.db.models.functions import Lower, StrIndex

from books.models import (
    AuthorIDs,
    CatalogWork,
    IdentityMappingWork,
    ProcessedWork,
)
from books.results.results_identity import IdentifyResult, IdentifyResults

from .identity_controller_base import IdentityControllerBase

logger = structlog.get_logger(__name__)


class WorkController(IdentityControllerBase[ProcessedWork]):
    def __init__(self):
        pass

    def identify_all(self) -> IdentifyResults:
        results = IdentifyResults()

        for process_work in ProcessedWork.objects.all():
            try:
                result = self.identify_single(process_work)
                field: str = result.name
                setattr(results, field, getattr(results, field, 0) + 1)
            except ValueError, AuthorIDs.DoesNotExist, DatabaseError:
                logger.exception("identify work failed")
                results.error += 1

        return results

    def identify_by_import(self, import_id: int) -> IdentifyResults:
        results = IdentifyResults()

        for process_author in ProcessedWork.objects.filter(
            provenance_record__provenance_import_id=import_id
        ):
            try:
                result = self.identify_single(process_author)
                field = result.name
                setattr(results, field, getattr(results, field) + 1)
            except ValueError, AuthorIDs.DoesNotExist, DatabaseError:
                logger.exception("identify work failed")
                results.error += 1

        return results

    def identify_single(self, process_record: ProcessedWork) -> IdentifyResult:
        identitymap = IdentityMappingWork.objects.filter(processed_work=process_record).first()
        if identitymap and identitymap.manual_override:
            return IdentifyResult.existing_manual_override

        # convenient variables
        title = process_record.data["title"]
        first_published_year = process_record.data.get("first_published_year", None)

        perfect_match = CatalogWork.objects.filter(
            Q(title__iexact=title)
            & (Q(first_published_year=first_published_year) | Q(first_published_year__isnull=True))
        ).first()

        if perfect_match:
            # should note if there's more than one perfect match
            return self._handle_match(process_record, identitymap, perfect_match)

        good_match = CatalogWork.objects.filter(title__iexact=title).first()

        if good_match:
            # should note if there's more than one good match
            return self._handle_match(process_record, identitymap, good_match)

        # this complicated thing does:
        # title (variable) in "title" (sql field) or "title" (sql field) in title (variable)
        possible_match = CatalogWork.objects.alias(
            title_in_variable=StrIndex(
                Lower(Value(title)),
                Lower(F("title")),
            )
        ).filter(Q(title__icontains=title) | Q(title_in_variable__gt=0))

        def similarity(a: str, b: str) -> float:
            return SequenceMatcher(None, a.casefold(), b.casefold()).ratio()

        best_match = max(
            possible_match.all(),
            key=lambda work: similarity(title, work.title),
            default=None,
        )

        if best_match:
            return self._handle_match(process_record, identitymap, best_match)

        # otherwise, make a new record

        if identitymap:
            # just keep the existing mapping
            return IdentifyResult.existing_to_existing
        else:
            catalog_work = CatalogWork.objects.create(
                title=process_record.data["title"],
                description=process_record.data["description"],
                first_published_date=process_record.data["first_published_date"],
                first_published_year=process_record.data["first_published_year"],
                first_published_century=process_record.data["first_published_century"],
            )

            IdentityMappingWork.objects.create(
                processed_work=process_record,
                catalog_work=catalog_work,
            )
            return IdentifyResult.new_to_new

    def _handle_match(
        self,
        process_record: ProcessedWork,
        identitymap: IdentityMappingWork | None,
        work: CatalogWork,
    ) -> IdentifyResult:
        if identitymap:
            identitymap.catalog_work = work
            identitymap.save()
            return IdentifyResult.existing_to_existing
        else:
            IdentityMappingWork.objects.create(
                processed_work=process_record,
                catalog_work=work,
            )
            return IdentifyResult.new_to_existing
