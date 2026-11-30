import traceback
from difflib import SequenceMatcher

from django.db import DatabaseError
from django.db.models import F, Q, Value
from django.db.models.functions import Lower, StrIndex

from books.models import (
    AuthorIDs,
    CatalogWork,
    IdentityMappingWorkProcessedToCatalog,
    ProcessedWork,
)

from .identity_controller import IdentityController
from .results import IdentifyResult, IdentifyResults


class WorkController(IdentityController[ProcessedWork]):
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
                traceback.print_exc()
                results.error += 1

        return results

    def identify_single(self, process_record: ProcessedWork) -> IdentifyResult:
        identitymap = IdentityMappingWorkProcessedToCatalog.objects.filter(
            processed_work=process_record
        ).first()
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
            print("trying to match " + process_record.data["author_id"])
            author = AuthorIDs.objects.get(pk=process_record.data["author_id"])

            catalog_work = CatalogWork.objects.create(
                title=process_record.data["title"],
                author=author.catalog_author,
                description=process_record.data["description"],
                first_published_date=process_record.data["first_published_date"],
                first_published_year=process_record.data["first_published_year"],
                first_published_century=process_record.data["first_published_century"],
                language=None,  # process_record.data["language"],
            )

            IdentityMappingWorkProcessedToCatalog.objects.create(
                processed_work=process_record,
                catalog_work=catalog_work,
            )
            return IdentifyResult.new_to_new

    def _handle_match(
        self,
        process_record: ProcessedWork,
        identitymap: IdentityMappingWorkProcessedToCatalog | None,
        work: CatalogWork,
    ) -> IdentifyResult:
        if identitymap:
            identitymap.catalog_work = work
            identitymap.save()
            return IdentifyResult.existing_to_existing
        else:
            IdentityMappingWorkProcessedToCatalog.objects.create(
                processed_work=process_record,
                catalog_work=work,
            )
            return IdentifyResult.new_to_existing
