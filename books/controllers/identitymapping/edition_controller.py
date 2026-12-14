from difflib import SequenceMatcher

import structlog
from django.db import DatabaseError
from django.db.models import F, Q, Value
from django.db.models.functions import Lower, StrIndex
from ninja import Schema
from structlog.contextvars import bound_contextvars

from books.models import (
    ISBN,
    CatalogEdition,
    EditionContributor,
    IdentityMappingEdition,
    ProcessedEdition,
)
from books.models.processed_data_schemas import ProcessedContributor
from books.results.results_identity import AuthorConnectionsInner, IdentifyResult, IdentifyResults

from .common import get_author_from_contributor_record
from .identity_controller_base import IdentityControllerBase

logger = structlog.get_logger(__name__)


class ISBNFoundMissing(Schema):
    found: int = 0
    missing: int = 0


class EditionController(IdentityControllerBase[ProcessedEdition]):
    def __init__(self):
        pass

    def identify_all(self) -> IdentifyResults:
        results = IdentifyResults()

        for process_edition in ProcessedEdition.objects.all():
            with bound_contextvars(process_edition=process_edition):
                try:
                    result = self.identify_single(process_edition)
                    field: str = result.name
                    setattr(results, field, getattr(results, field, 0) + 1)
                except ValueError, DatabaseError:
                    logger.exception("identify work failed")
                    results.error += 1

        return results

    def identify_by_import(self, import_id: int) -> IdentifyResults:
        results = IdentifyResults()

        for process_edition in ProcessedEdition.objects.filter(
            provenance_record__provenance_import_id=import_id
        ):
            with bound_contextvars(process_edition=process_edition):
                try:
                    result = self.identify_single(process_edition)
                    field = result.name
                    setattr(results, field, getattr(results, field) + 1)
                except ValueError, DatabaseError:
                    logger.exception("identify edition failed")
                    results.error += 1

        return results

    def identify_single(self, process_record: ProcessedEdition) -> IdentifyResult:
        logger.debug("identifying edition")

        identitymap = IdentityMappingEdition.objects.filter(
            processed_edition=process_record
        ).first()
        if identitymap and identitymap.manual_override:
            return IdentifyResult.existing_manual_override

        # there are two types of books: with-isbn and without-isbn
        # if there is no isbn, we assume that is not a mistake, and we only match to other books without an isbn
        isbns = process_record.get_isbns()
        if isbns:
            return self._identify_single_with_isbn(process_record, identitymap, isbns)
        else:
            return self._identify_single_with_no_isbn(process_record, identitymap)

    def _identify_single_with_isbn(
        self,
        process_record: ProcessedEdition,
        identitymap: IdentityMappingEdition | None,
        isbns: list[str],
    ) -> IdentifyResult:
        logger.debug("identifying with isbn")
        for isbn in isbns:
            isbnobj = ISBN.objects.filter(pk=isbn).first()
            if isbnobj is not None:
                if identitymap:
                    identitymap.catalog_edition = isbnobj.catalog_edition
                    identitymap.save()
                    return IdentifyResult.existing_to_existing
                else:
                    IdentityMappingEdition.objects.create(
                        processed_edition=process_record,
                        catalog_edition=isbnobj.catalog_edition,
                    )
                    return IdentifyResult.new_to_existing

        catalog_edition = CatalogEdition.objects.create(
            title=process_record.data["title"],
            subtitle=process_record.data["subtitle"],
            description=process_record.data["description"] or "",
            year_published=process_record.data["year_published"] or None,
            pages=process_record.data["pages"],
            work=None,
        )
        self.add_isbns(process_record, catalog_edition)
        self.attach_contributors(process_record.data["contributors"], catalog_edition)

        if identitymap:
            identitymap.catalog_edition = catalog_edition
            identitymap.save()
            return IdentifyResult.existing_to_existing
        else:
            IdentityMappingEdition.objects.create(
                processed_edition=process_record,
                catalog_edition=catalog_edition,
            )
            return IdentifyResult.new_to_new

    def _identify_single_with_no_isbn(
        self,
        process_record: ProcessedEdition,
        identitymap: IdentityMappingEdition | None,
    ) -> IdentifyResult:
        logger.debug("identifying without isbn")

        # todo:
        # in the below, do we also want to match on author?
        # on a perfect id == id?
        # or on a strong name similarity?

        # convenient variables
        title = process_record.data["title"]
        year_published = process_record.data["year_published"]

        editions_no_isbn = CatalogEdition.objects.filter(isbns__isnull=True)

        # first look for an exact match

        perfect_match = editions_no_isbn.filter(
            Q(title__iexact=title)
            & (Q(year_published=year_published) | Q(year_published__isnull=True))
        ).first()
        if perfect_match:
            if identitymap:
                identitymap.catalog_edition = perfect_match
                identitymap.save()
                self.attach_contributors(process_record.data["contributors"], perfect_match)
                return IdentifyResult.existing_to_existing
            else:
                IdentityMappingEdition.objects.create(
                    processed_edition=process_record,
                    catalog_edition=perfect_match,
                )
                self.add_isbns(process_record, perfect_match)
                self.attach_contributors(process_record.data["contributors"], perfect_match)
                return IdentifyResult.new_to_existing

        # then look for a close match

        # this complicated thing does:
        # title (variable) in "title" (sql field) or "title" (sql field) in title (variable)
        possible_match = editions_no_isbn.alias(
            title_in_variable=StrIndex(
                Lower(Value(title)),
                Lower(F("title")),
            )
        ).filter(
            (Q(title__icontains=title) | Q(title_in_variable__gt=0))
            & (Q(year_published=year_published) | Q(year_published__isnull=True))
        )

        def similarity(a: str, b: str) -> float:
            return SequenceMatcher(None, a.casefold(), b.casefold()).ratio()

        best_match = max(
            possible_match.all(),
            key=lambda work: similarity(title, work.title),
            default=None,
        )

        if best_match:
            if identitymap:
                identitymap.catalog_edition = best_match
                identitymap.save()
                return IdentifyResult.existing_to_existing
            else:
                IdentityMappingEdition.objects.create(
                    processed_edition=process_record,
                    catalog_edition=best_match,
                )
                self.attach_contributors(process_record.data["contributors"], best_match)
                return IdentifyResult.new_to_existing

        # if nothing matches, create a new entry

        catalog_edition = CatalogEdition.objects.create(
            title=process_record.data["title"],
            subtitle=process_record.data["subtitle"],
            description=process_record.data["description"] or "",
            year_published=process_record.data["year_published"] or None,
            pages=process_record.data["pages"] or None,
            work=None,
        )
        IdentityMappingEdition.objects.create(
            processed_edition=process_record,
            catalog_edition=catalog_edition,
        )
        self.attach_contributors(process_record.data["contributors"], catalog_edition)

        return IdentifyResult.new_to_new

    def add_isbns(self, process_record: ProcessedEdition, catalog_edition: CatalogEdition):
        for isbn13 in process_record.get_isbns():
            ISBN.objects.update_or_create(
                isbn13=isbn13, defaults={"catalog_edition": catalog_edition}
            )

    def attach_contributors(
        self, contributors: list[ProcessedContributor], catalog_edition: CatalogEdition
    ):
        for contributor in contributors:
            contributor = ProcessedContributor.model_validate(contributor)

            catalog_author = get_author_from_contributor_record(contributor)

            if catalog_author is None:
                logger.warning("didn't find a catalog author for", contributor=str(contributor))
                continue

            _, created = EditionContributor.objects.get_or_create(
                catalog_edition=catalog_edition,
                catalog_author=catalog_author,
                role=contributor.role,
            )
            if created:
                logger.debug("author by id was added to edition", catalog_author=catalog_author)
            else:
                logger.debug(
                    "author by id already existed on edition", catalog_author=catalog_author
                )

    def map_authors(self) -> AuthorConnectionsInner:
        # todo
        pass
