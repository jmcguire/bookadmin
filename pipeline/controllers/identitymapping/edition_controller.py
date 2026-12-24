import structlog
from django.db import DatabaseError
from ninja import Schema
from structlog.contextvars import bound_contextvars

from catalog.models import (
    ISBN,
    CatalogEdition,
    CatalogWork,
    EditionContributor,
)
from pipeline.models import (
    IdentityMappingEdition,
    ProcessedEdition,
)
from pipeline.models.processed_data_schemas import ProcessedContributor
from pipeline.results.results_identity import (
    AuthorConnectionsInner,
    IdentifyResult,
    IdentifyResults,
)

from .common import get_author_from_contributor_record
from .identity_controller_base import IdentityControllerBase

logger = structlog.get_logger(__name__)


class ISBNFoundMissing(Schema):
    found: int = 0
    missing: int = 0


class EditionController(IdentityControllerBase[ProcessedEdition, CatalogEdition]):
    catalog_model = CatalogEdition

    def __init__(self):
        pass

    def identify_all(self) -> IdentifyResults:
        results = IdentifyResults()

        for process_edition in ProcessedEdition.objects.all().iterator():
            with bound_contextvars(process_edition=process_edition):
                try:
                    result = self.identify_single(process_edition)
                    field: str = result.name
                    setattr(results, field, getattr(results, field, 0) + 1)
                except ValueError, DatabaseError:
                    logger.exception("identify edition failed")
                    results.error += 1

        return results

    def identify_by_import(self, import_id: int) -> IdentifyResults:
        results = IdentifyResults()

        for process_edition in (
            ProcessedEdition.objects.filter(provenance_record__provenance_import_id=import_id)
            .distinct()
            .iterator()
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
                return self._handle_match(process_record, identitymap, isbnobj.catalog_edition)

        return self._create_new(process_record, identitymap)

    def _identify_single_with_no_isbn(
        self,
        process_record: ProcessedEdition,
        identitymap: IdentityMappingEdition | None,
    ) -> IdentifyResult:
        logger.debug("identifying without isbn")

        result = self._perfect_match(process_record)
        if result:
            return self._handle_match(process_record, identitymap, result)

        result = self._good_match(process_record)
        if result:
            return self._handle_match(process_record, identitymap, result)

        result = self._ok_match(process_record)
        if result:
            return self._handle_match(process_record, identitymap, result)

        return self._create_new(process_record, identitymap)

    def _handle_match(
        self,
        process_record: ProcessedEdition,
        identitymap: IdentityMappingEdition | None,
        catalog_edition: CatalogEdition,
    ) -> IdentifyResult:
        if identitymap:
            identitymap.catalog_edition = catalog_edition
            identitymap.save()
            self._attach_contributors(process_record.data["contributors"], catalog_edition)
            return IdentifyResult.existing_to_existing
        else:
            IdentityMappingEdition.objects.create(
                processed_edition=process_record,
                catalog_edition=catalog_edition,
            )
            self._attach_contributors(process_record.data["contributors"], catalog_edition)
            return IdentifyResult.new_to_new

    def _create_new(
        self, process_record: ProcessedEdition, identitymap: IdentityMappingEdition | None
    ) -> IdentifyResult:
        if identitymap:
            # just keep the existing mapping
            logger.debug("no matches found. would make a new record, but one already exists")
            return IdentifyResult.existing_to_existing

        catalog_edition = CatalogEdition.objects.create(
            title=process_record.data["title"],
            subtitle=process_record.data["subtitle"],
            description=process_record.data["description"] or "",
            year_published=process_record.data["year_published"] or None,
            pages=process_record.data["pages"] or None,
            work=self._get_work(process_record.data["work"]),
            name_for_matching=process_record.data["name_for_matching"],
            year_for_matching=process_record.data["year_for_matching"],
        )

        for lang in process_record.data.get("langs", []):
            catalog_edition.add_lang(lang)

        self._attach_contributors(process_record.data["contributors"], catalog_edition)
        self._add_isbns(process_record.get_isbns(), catalog_edition)

        IdentityMappingEdition.objects.create(
            processed_edition=process_record,
            catalog_edition=catalog_edition,
        )
        return IdentifyResult.new_to_new

    def _add_isbns(self, isbns: list[str], catalog_edition: CatalogEdition):
        for isbn13 in isbns:
            ISBN.objects.update_or_create(
                isbn13=isbn13, defaults={"catalog_edition": catalog_edition}
            )

    def _attach_contributors(
        self, contributors: list[ProcessedContributor], catalog_edition: CatalogEdition
    ):
        for contributor in contributors:
            contributor = ProcessedContributor.model_validate(contributor)

            (catalog_author, forced_role) = get_author_from_contributor_record(contributor)

            if catalog_author is None:
                logger.warning("didn't find a catalog author for", contributor=str(contributor))
                continue

            _, created = EditionContributor.objects.get_or_create(
                catalog_edition=catalog_edition,
                catalog_author=catalog_author,
                role=forced_role if forced_role else contributor.role,
            )
            if created:
                logger.debug("author by id was added to edition", catalog_author=catalog_author)
            else:
                logger.debug(
                    "author by id already existed on edition", catalog_author=catalog_author
                )

    def _get_work(self, work: str) -> CatalogWork | None:
        location, id = work.split(":")

        match location:
            case "openlibrary":
                return CatalogWork.objects.filter(
                    identities__processed_work__provenance_record__external_id=id
                ).first()
            case "processed":
                return CatalogWork.objects.filter(
                    identities__processed_work__provenance_record__id=id
                ).first()
            case _:
                logger.error(
                    "can't attach work to edition, unknown work id",
                    work_location=location,
                    work_id=id,
                )
                return None

    def map_authors(self) -> AuthorConnectionsInner:
        # todo
        return AuthorConnectionsInner()
