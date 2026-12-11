import structlog
from django.db import DatabaseError
from django.db.models import Q
from django.db.models.functions import Length

from books.models import (
    AuthorIDs,
    CatalogAuthor,
    IdentityMappingAuthor,
    ProcessedAuthor,
)
from books.results.results_identity import IdentifyResult, IdentifyResults

from .identity_controller_base import IdentityControllerBase

logger = structlog.get_logger(__name__)


class AuthorController(IdentityControllerBase[ProcessedAuthor]):
    def __init__(self):
        pass

    def identify_all(self) -> IdentifyResults:
        results = IdentifyResults()

        for process_author in ProcessedAuthor.objects.all():
            try:
                result = self.identify_single(process_author)
                field = result.name
                setattr(results, field, getattr(results, field) + 1)
            except ValueError, AuthorIDs.DoesNotExist, DatabaseError:
                logger.exception("identify work failed")
                results.error += 1

        return results

    def identify_by_import(self, import_id: int) -> IdentifyResults:
        results = IdentifyResults()

        for process_author in ProcessedAuthor.objects.filter(
            provenance_record__provenance_import_id=import_id
        ):
            try:
                result = self.identify_single(process_author)
                field = result.name
                setattr(results, field, getattr(results, field) + 1)
            except ValueError, AuthorIDs.DoesNotExist, DatabaseError:
                logger.exception("identify author failed")
                results.error += 1

        return results

    def identify_single(self, process_record: ProcessedAuthor) -> IdentifyResult:
        identitymap = IdentityMappingAuthor.objects.filter(processed_author=process_record).first()
        if identitymap and identitymap.manual_override:
            return IdentifyResult.existing_manual_override

        # convenient variables
        family_name = process_record.data["family_name"].lower()
        given_name = process_record.data["given_name"].lower()
        birthday = process_record.data["birthday"] if process_record.data["birthday"] else None
        birthyear = process_record.data["birthyear"]
        century_active = process_record.data["century_active"]

        possible_matches = CatalogAuthor.objects.filter(
            Q(family_name__iexact=family_name)
            & (
                (Q(birthday=birthday) | Q(birthyear=birthyear) | Q(century_active=century_active))
                | (
                    Q(birthday__isnull=True)
                    & Q(birthyear__isnull=True)
                    & Q(century_active__isnull=True)
                )
            )
        )
        if possible_matches.count():
            # almost certainly a match
            # get all objects, and search for the one that matches the first name the best
            best_choice = None
            for catalog_author in possible_matches.order_by(Length("given_name")):
                if given_name == catalog_author.given_name.lower():
                    if identitymap:
                        identitymap.catalog_author = catalog_author
                        identitymap.save()
                        return IdentifyResult.existing_to_existing
                    else:
                        IdentityMappingAuthor.objects.create(
                            processed_author=process_record,
                            catalog_author=catalog_author,
                        )
                        self.add_external_ids(process_record, catalog_author)
                        return IdentifyResult.new_to_existing
                elif (
                    catalog_author.given_name
                    and given_name[0:1] == catalog_author.given_name.lower()[0:1]
                    and not best_choice
                ):
                    # it's a good choice so far
                    best_choice = catalog_author

            if best_choice:
                # we didn't find an exact first name match, but we did find an partial match
                if identitymap:
                    identitymap.catalog_author = best_choice
                    identitymap.save()
                    return IdentifyResult.existing_to_existing
                else:
                    IdentityMappingAuthor.objects.create(
                        processed_author=process_record,
                        catalog_author=best_choice,
                    )
                    self.add_external_ids(process_record, best_choice)
                    return IdentifyResult.new_to_existing

        # otherwise, make a new record

        if identitymap:
            # just keep the existing mapping
            return IdentifyResult.existing_to_existing
        else:
            catalog_author = CatalogAuthor.objects.create(
                family_name=process_record.data["family_name"],
                given_name=process_record.data["given_name"],
                birthday=process_record.data["birthday"] or None,
                birthyear=process_record.data["birthyear"],
                century_active=process_record.data["century_active"],
            )

            IdentityMappingAuthor.objects.create(
                processed_author=process_record,
                catalog_author=catalog_author,
            )

            self.add_external_ids(process_record, catalog_author)
            return IdentifyResult.new_to_new

    def add_external_ids(self, process_record: ProcessedAuthor, catalog_author: CatalogAuthor):
        AuthorIDs.objects.update_or_create(
            external_id=process_record.data["external_id"], catalog_author=catalog_author
        )
