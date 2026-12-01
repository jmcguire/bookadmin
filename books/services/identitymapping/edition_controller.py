import traceback
from difflib import SequenceMatcher

from django.db import DatabaseError
from django.db.models import F, Q, Value
from django.db.models.functions import Lower, StrIndex
from ninja import Schema

from books.models import (
    ISBN,
    AuthorIDs,
    CatalogEdition,
    IdentityMappingEditionProcessedToCatalog,
    ProcessedEdition,
    ProvenanceWork,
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
            print("identifying " + process_edition.record_title)
            try:
                result = self.identify_single(process_edition)
                field: str = result.name
                setattr(results, field, getattr(results, field, 0) + 1)
            except ValueError, AuthorIDs.DoesNotExist, DatabaseError:
                traceback.print_exc()
                results.error += 1

        return results

    def identify_single(self, process_record: ProcessedEdition) -> IdentifyResult:
        identitymap = IdentityMappingEditionProcessedToCatalog.objects.filter(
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
        identitymap: IdentityMappingEditionProcessedToCatalog | None,
        isbns: list[str],
    ) -> IdentifyResult:
        print(" with isbn")
        for isbn in isbns:
            isbnobj = ISBN.objects.get(isbn)
            if isbnobj:
                if identitymap:
                    identitymap.catalog_edition = isbnobj.catalog_edition
                    identitymap.save()
                    return IdentifyResult.existing_to_existing
                else:
                    IdentityMappingEditionProcessedToCatalog.objects.create(
                        processed_edition=process_record,
                        catalog_edition=isbnobj.catalog_edition,
                    )
                    return IdentifyResult.new_to_existing

        work = ProvenanceWork.objects.get(
            external_id=process_record.data["work"]
        ).processed.identity.catalog_work

        catalog_edition = CatalogEdition.objects.create(
            title=process_record.data["title"],
            description=process_record.data["description"],
            translator=process_record.data["translator"] or None,
            introduction_by=process_record.data["introduction_by"] or None,
            year_published=process_record.data["year_published"] or None,
            publisher=None,  # process_record.data["publisher"],
            pages=process_record.data["pages"],
            work=work,
            language=None,
        )

        if identitymap:
            identitymap.catalog_edition = catalog_edition
            identitymap.save()
            return IdentifyResult.existing_to_new
        else:
            IdentityMappingEditionProcessedToCatalog.objects.create(
                processed_edition=process_record,
                catalog_edition=catalog_edition,
            )
            return IdentifyResult.new_to_new

    def _identify_single_with_no_isbn(
        self,
        process_record: ProcessedEdition,
        identitymap: IdentityMappingEditionProcessedToCatalog | None,
    ) -> IdentifyResult:
        print(" no isbn")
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
                return IdentifyResult.existing_to_new
            else:
                IdentityMappingEditionProcessedToCatalog.objects.create(
                    processed_edition=process_record,
                    catalog_edition=perfect_match,
                )
                self.add_isbns(process_record, perfect_match)
                return IdentifyResult.new_to_existing

        # then look for a close match

        # this complicated thing does:
        # title (variable) in "title" (sql field) or "title" (sql field) in title (variable)
        possible_match = editions_no_isbn.alias(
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
            if identitymap:
                identitymap.catalog_edition = best_match
                identitymap.save()
                return IdentifyResult.existing_to_new
            else:
                IdentityMappingEditionProcessedToCatalog.objects.create(
                    processed_edition=process_record,
                    catalog_edition=best_match,
                )
                self.add_isbns(process_record, best_match)
                return IdentifyResult.new_to_existing

        # if nothing matches, create a new entry

        work = ProvenanceWork.objects.get(
            external_id=process_record.data["work"]
        ).processed.identity.catalog_work

        catalog_edition = CatalogEdition.objects.create(
            title=process_record.data["title"],
            description=process_record.data["description"],
            translator=process_record.data["translator"] or None,
            introduction_by=process_record.data["introduction_by"] or None,
            year_published=process_record.data["year_published"] or None,
            publisher=None,  # process_record.data["publisher"]
            pages=process_record.data["pages"] or None,
            work=work,
            language=None,
        )
        IdentityMappingEditionProcessedToCatalog.objects.create(
            processed_edition=process_record,
            catalog_edition=catalog_edition,
        )
        self.add_isbns(process_record, catalog_edition)

        return IdentifyResult.new_to_new

    def add_isbns(self, process_record: ProcessedEdition, catalog_edition: CatalogEdition):
        for isbn13 in process_record.get_isbns():
            ISBN.objects.update_or_create(
                isbn13=isbn13, default={"catalog_edition": catalog_edition}
            )
