from difflib import SequenceMatcher

import structlog
from django.db import DatabaseError
from django.db.models import F, Q, Value
from django.db.models.functions import Lower, StrIndex
from structlog.contextvars import bound_contextvars

from books.models import (
    CatalogWork,
    IdentityMappingWork,
    ProcessedWork,
    WorkContributor,
)
from books.models.processed_data_schemas import ProcessedContributor
from books.results.results_identity import AuthorConnectionsInner, IdentifyResult, IdentifyResults

from .common import get_author_from_contributor_record
from .identity_controller_base import IdentityControllerBase

logger = structlog.get_logger(__name__)


class WorkController(IdentityControllerBase[ProcessedWork]):
    def __init__(self):
        pass

    def identify_all(self) -> IdentifyResults:
        results = IdentifyResults()

        for process_work in ProcessedWork.objects.all():
            with bound_contextvars(process_work=process_work):
                try:
                    result = self.identify_single(process_work)
                    field: str = result.name
                    setattr(results, field, getattr(results, field, 0) + 1)
                except ValueError, DatabaseError:
                    logger.exception("identify work failed")
                    results.error += 1

        return results

    def identify_by_import(self, import_id: int) -> IdentifyResults:
        results = IdentifyResults()

        for process_work in ProcessedWork.objects.filter(
            provenance_record__provenance_import_id=import_id
        ):
            with bound_contextvars(process_work=process_work):
                try:
                    result = self.identify_single(process_work)
                    field = result.name
                    setattr(results, field, getattr(results, field) + 1)
                except ValueError, DatabaseError:
                    logger.exception("identify work failed")
                    results.error += 1

        return results

    def identify_single(self, process_record: ProcessedWork) -> IdentifyResult:
        logger.debug("identifying work")

        identitymap = IdentityMappingWork.objects.filter(processed_work=process_record).first()
        if identitymap and identitymap.manual_override:
            return IdentifyResult.existing_manual_override

        # convenient variables
        title = process_record.data["title"]
        first_published_year = process_record.data.get("first_published_year", None)

        perfect_matches = list(
            CatalogWork.objects.filter(
                Q(title__iexact=title)
                & (
                    Q(first_published_year=first_published_year)
                    | Q(first_published_year__isnull=True)
                )
            )[:2]
        )

        if perfect_matches:
            logger.debug("found a perfect match")
            if len(perfect_matches) > 1:
                logger.debug(
                    "more than one perfect match",
                    title=title,
                    first_published_year=first_published_year,
                )
            return self._handle_match(process_record, identitymap, perfect_matches[0])

        good_matches = list(CatalogWork.objects.filter(title__iexact=title)[:2])

        if good_matches:
            logger.debug("found a good match")
            if len(perfect_matches) > 1:
                logger.debug("more than one good match", title=title)
            return self._handle_match(process_record, identitymap, good_matches[0])

        # this complicated thing does:
        # title (variable) in "title" (sql field) or "title" (sql field) in title (variable)
        possible_match = CatalogWork.objects.alias(
            title_in_variable=StrIndex(
                Lower(Value(title)),
                Lower(F("title")),
            )
        ).filter(
            (Q(title__icontains=title) | Q(title_in_variable__gt=0))
            & Q(first_published_year=first_published_year)
            | Q(first_published_year__isnull=True)
        )

        def similarity(a: str, b: str) -> float:
            return SequenceMatcher(None, a.casefold(), b.casefold()).ratio()

        best_match = max(
            possible_match.all(),
            key=lambda work: similarity(title, work.title),
            default=None,
        )

        if best_match:
            logger.debug("found a okay match")
            return self._handle_match(process_record, identitymap, best_match)

        # otherwise, make a new record

        if identitymap:
            # just keep the existing mapping
            logger.debug("no matches found. would make a new record, but one already exists")
            return IdentifyResult.existing_to_existing
        else:
            catalog_work = CatalogWork.objects.create(
                title=process_record.data["title"],
                description=process_record.data["description"],
                first_published_date=process_record.data["first_published_date"],
                first_published_year=process_record.data["first_published_year"],
                first_published_century=process_record.data["first_published_century"],
            )
            logger.debug("made a new record", catalog_work=str(catalog_work))

            IdentityMappingWork.objects.create(
                processed_work=process_record,
                catalog_work=catalog_work,
            )

            self.attach_contributors(process_record.data["contributors"], catalog_work)
            return IdentifyResult.new_to_new

    def _handle_match(
        self,
        process_record: ProcessedWork,
        identitymap: IdentityMappingWork | None,
        catalog_work: CatalogWork,
    ) -> IdentifyResult:
        if identitymap:
            identitymap.catalog_work = catalog_work
            identitymap.save()

            self.attach_contributors(process_record.data["contributors"], catalog_work)
            return IdentifyResult.existing_to_existing
        else:
            IdentityMappingWork.objects.create(
                processed_work=process_record,
                catalog_work=catalog_work,
            )
            self.attach_contributors(process_record.data["contributors"], catalog_work)
            return IdentifyResult.new_to_existing

    def attach_contributors(
        self, contributors: list[ProcessedContributor], catalog_work: CatalogWork
    ):
        for contributor in contributors:
            contributor = ProcessedContributor.model_validate(contributor)

            catalog_author = get_author_from_contributor_record(contributor)

            if catalog_author is None:
                logger.warning("didn't find a catalog author for", contributor=str(contributor))
                continue

            _, created = WorkContributor.objects.get_or_create(
                catalog_work=catalog_work,
                catalog_author=catalog_author,
                role=contributor.role,
            )
            if created:
                logger.debug("author by id was added to work", catalog_author=catalog_author)
            else:
                logger.debug("author by id already existed on work", catalog_author=catalog_author)

    def map_authors(self) -> AuthorConnectionsInner:
        # todo
        pass
