import structlog
from django.db import DatabaseError
from django.db.models import Q
from structlog.contextvars import bound_contextvars

from pipeline.models import (
    CatalogAuthor,
    IdentityMappingAuthor,
    ProcessedAuthor,
)
from pipeline.results.results_identity import IdentifyResult, IdentifyResults

from .identity_controller_base import IdentityControllerBase

logger = structlog.get_logger(__name__)


class AuthorController(IdentityControllerBase[ProcessedAuthor, CatalogAuthor]):
    catalog_model = CatalogAuthor

    def __init__(self):
        pass

    def identify_all(self) -> IdentifyResults:
        results = IdentifyResults()

        for process_author in ProcessedAuthor.objects.all().iterator():
            try:
                result = self.identify_single(process_author)
                field = result.name
                setattr(results, field, getattr(results, field) + 1)
            except ValueError, DatabaseError:
                logger.exception("identify author failed")
                results.error += 1

        return results

    def identify_by_import(self, import_id: int) -> IdentifyResults:
        results = IdentifyResults()

        for process_author in (
            ProcessedAuthor.objects.filter(provenance_record__provenance_import_id=import_id)
            .distinct()
            .iterator()
        ):
            try:
                result = self.identify_single(process_author)
                field = result.name
                setattr(results, field, getattr(results, field) + 1)
            except ValueError, DatabaseError:
                logger.exception("identify author failed")
                results.error += 1

        return results

    def identify_single(self, process_record: ProcessedAuthor) -> IdentifyResult:
        identitymap = IdentityMappingAuthor.objects.filter(processed_author=process_record).first()
        if identitymap and identitymap.manual_override:
            return IdentifyResult.existing_manual_override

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
        process_record: ProcessedAuthor,
        identitymap: IdentityMappingAuthor | None,
        catalog_author: CatalogAuthor,
    ) -> IdentifyResult:
        if identitymap:
            identitymap.catalog_author = catalog_author
            identitymap.save()
            return IdentifyResult.existing_to_existing
        else:
            IdentityMappingAuthor.objects.create(
                processed_author=process_record,
                catalog_author=catalog_author,
            )
            return IdentifyResult.new_to_existing

    def _create_new(
        self, process_record: ProcessedAuthor, identitymap: IdentityMappingAuthor | None
    ) -> IdentifyResult:
        if identitymap:
            # just keep the existing mapping
            return IdentifyResult.existing_to_existing

        catalog_author = CatalogAuthor.objects.create(
            family_name=process_record.data["family_name"],
            given_name=process_record.data["given_name"],
            birthday=process_record.data["birthday"] or None,
            birthyear=process_record.data["birthyear"],
            century_active=process_record.data["century_active"],
            name_for_matching=process_record.data["name_for_matching"],
            year_for_matching=process_record.data["year_for_matching"],
        )

        for nation in process_record.data.get("nationalities", []):
            catalog_author.add_nationality(nation)

        IdentityMappingAuthor.objects.create(
            processed_author=process_record,
            catalog_author=catalog_author,
        )

        return IdentifyResult.new_to_new
