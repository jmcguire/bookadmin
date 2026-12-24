import structlog
from django.db import DatabaseError
from structlog.contextvars import bound_contextvars

from catalog.models import (
    CatalogWork,
    WorkContributor,
)
from pipeline.models import (
    IdentityMappingWork,
    ProcessedWork,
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


class WorkController(IdentityControllerBase[ProcessedWork, CatalogWork]):
    catalog_model = CatalogWork

    def __init__(self):
        pass

    def identify_all(self) -> IdentifyResults:
        results = IdentifyResults()

        for process_work in ProcessedWork.objects.all().iterator():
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

        for process_work in (
            ProcessedWork.objects.filter(provenance_record__provenance_import_id=import_id)
            .distinct()
            .iterator()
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

        result = self._perfect_match(process_record)
        if result:
            logger.debug("found a perfect match")
            return self._handle_match(process_record, identitymap, result)

        result = self._good_match(process_record)
        if result:
            logger.debug("found a good match")
            return self._handle_match(process_record, identitymap, result)

        result = self._ok_match(process_record)
        if result:
            logger.debug("found an ok match")
            return self._handle_match(process_record, identitymap, result)

        logger.debug("didn't find a match, creating")
        return self._create_new(process_record, identitymap)

    def _handle_match(
        self,
        process_record: ProcessedWork,
        identitymap: IdentityMappingWork | None,
        catalog_work: CatalogWork,
    ) -> IdentifyResult:
        if identitymap:
            identitymap.catalog_work = catalog_work
            identitymap.save()
            self._attach_contributors(process_record.data["contributors"], catalog_work)
            return IdentifyResult.existing_to_existing
        else:
            IdentityMappingWork.objects.create(
                processed_work=process_record,
                catalog_work=catalog_work,
            )
            self._attach_contributors(process_record.data["contributors"], catalog_work)
            return IdentifyResult.new_to_existing

    def _create_new(
        self, process_record: ProcessedWork, identitymap: IdentityMappingWork | None
    ) -> IdentifyResult:

        if identitymap:
            # just keep the existing mapping
            logger.debug("no matches found. would make a new record, but one already exists")
            return IdentifyResult.existing_to_existing

        catalog_work = CatalogWork.objects.create(
            title=process_record.data["title"],
            description=process_record.data["description"],
            first_published_date=process_record.data["first_published_date"],
            first_published_year=process_record.data["first_published_year"],
            first_published_century=process_record.data["first_published_century"],
            name_for_matching=process_record.data["name_for_matching"],
            year_for_matching=process_record.data["year_for_matching"],
        )
        logger.debug("made a new record", catalog_work=str(catalog_work))

        IdentityMappingWork.objects.create(
            processed_work=process_record,
            catalog_work=catalog_work,
        )

        self._attach_contributors(process_record.data["contributors"], catalog_work)

        return IdentifyResult.new_to_new

    def _attach_contributors(
        self, contributors: list[ProcessedContributor], catalog_work: CatalogWork
    ):
        for contributor in contributors:
            contributor = ProcessedContributor.model_validate(contributor)

            (catalog_author, forced_role) = get_author_from_contributor_record(contributor)

            if catalog_author is None:
                logger.warning("didn't find a catalog author for", contributor=str(contributor))
                continue

            _, created = WorkContributor.objects.get_or_create(
                catalog_work=catalog_work,
                catalog_author=catalog_author,
                role=forced_role if forced_role else contributor.role,
            )
            if created:
                logger.debug("author by id was added to work", catalog_author=catalog_author)
            else:
                logger.debug("author by id already existed on work", catalog_author=catalog_author)

    def map_authors(self) -> AuthorConnectionsInner:
        # todo
        return AuthorConnectionsInner()
