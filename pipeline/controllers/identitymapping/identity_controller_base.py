from abc import ABC, abstractmethod

import structlog

from pipeline.models import ProcessedBase
from pipeline.models.catalog import CatalogFieldsForMatching
from pipeline.results.results_identity import IdentifyResult, IdentifyResults

from .common import similarity_on_normalized_strings

logger = structlog.get_logger(__name__)


class IdentityControllerBase[T: ProcessedBase, U: CatalogFieldsForMatching](ABC):
    catalog_model: type[U]

    @abstractmethod
    def identify_all(self) -> IdentifyResults:
        pass

    @abstractmethod
    def identify_by_import(self, import_id: int) -> IdentifyResults:
        pass

    @abstractmethod
    def identify_single(self, process_record: T) -> IdentifyResult:
        pass

    # title and year matches
    def _perfect_match(self, process_record: T) -> U | None:
        name_for_matching = process_record.data["name_for_matching"]
        year_for_matching = process_record.data["year_for_matching"]

        perfect_matches = list(
            self.catalog_model._default_manager.filter(
                name_for_matching=name_for_matching,
                year_for_matching=year_for_matching,
            )[:2]
        )

        if not perfect_matches:
            return None

        logger.info("found a perfect match")
        if len(perfect_matches) > 1:
            logger.info(
                "more than one perfect match",
                name_for_matching=name_for_matching,
                year_for_matching=year_for_matching,
            )

        return perfect_matches[0]

    # title matches + something else
    def _good_match(self, process_record: T) -> U | None:
        return None

        # todo
        # match on title plus something else.
        # e.g one author in common

        # match authors if:
        # same name, each author of different editions of the same work

        # i'm building towards a post-identity matching step
        # where we match catalog to catalog entries

        name_for_matching = process_record.data["name_for_matching"]

        good_matches = list(
            self.catalog_model._default_manager.filter(name_for_matching__exact=name_for_matching)[
                :2
            ]
        )

        if not good_matches:
            return None

        logger.info("found a good match")
        if len(good_matches) > 1:
            logger.info("more than one good match", name_for_matching=name_for_matching)

        return good_matches[0]

    # year matches, and title mostly matches
    def _ok_match(self, process_record: T) -> U | None:
        name_for_matching = process_record.data["name_for_matching"]
        year_for_matching = process_record.data.get("year_for_matching", None)

        # this complicated thing does:
        # title (variable) in "title" (sql field) or "title" (sql field) in title (variable)
        possible_matches = self.catalog_model._default_manager.filter(
            year_for_matching=year_for_matching
        )

        best_match = max(
            possible_matches,
            key=lambda item: similarity_on_normalized_strings(
                name_for_matching, item.name_for_matching
            ),
            default=None,
        )

        if not best_match:
            return None

        score = similarity_on_normalized_strings(name_for_matching, best_match.name_for_matching)
        if score < 85:
            return None

        logger.info("found a ok match", score=score)
        return best_match
