import structlog
from django.core.exceptions import ObjectDoesNotExist
from rapidfuzz import fuzz

from catalog.common import ContributorRole
from catalog.models import (
    CatalogAuthor,
)
from pipeline.models import (
    ExternalIDtoProcessAuthor,
    ProcessedAuthor,
)
from pipeline.models.processed_data_schemas import ProcessedContributor, ProcessedContributorIDWhere

logger = structlog.get_logger(__name__)


def get_author_from_contributor_record(
    contributor: ProcessedContributor,
) -> tuple[CatalogAuthor | None, ContributorRole | None]:
    if contributor.key is not None:
        key = contributor.key

        processed_author: ProcessedAuthor

        try:
            match key.where:
                case ProcessedContributorIDWhere.OPENLIBRARY:
                    processed_id = "openlibrary:" + key.id
                    processed_author = ExternalIDtoProcessAuthor.objects.get(
                        pk=processed_id
                    ).processed_author
                case ProcessedContributorIDWhere.PROCESSEDRECORD:
                    processed_author = ProcessedAuthor.objects.get(pk=key.id)
        except ObjectDoesNotExist:
            return (None, None)

        logger.debug("found an author contribution via id", key=key)

        try:
            return (processed_author.identity.catalog_author, processed_author.data["forced_role"])
        except ObjectDoesNotExist:
            logger.warning("processed author doesn't have a catalog record yet", key=key)
            return (None, None)

    elif contributor.name is not None:
        matches = CatalogAuthor.objects.match_any_name(contributor.name)[:1]

        if len(matches) == 0:
            logger.warning(
                "didn't find an author for a contributor",
                name=contributor.name,
            )
            return (None, None)

        if len(matches) > 1:
            logger.warning(
                "found multiple authors for a contributor",
                name=contributor.name,
            )

        logger.debug("found an author contribution via name", name=contributor.name)

        return (matches[0], None)

    else:
        logger.warning("contributor record requires a key or a name, this had neither")
        return (None, None)


def similarity_on_normalized_strings(a: str, b: str) -> float:
    # assuming these are already normalized strings
    return fuzz.token_set_ratio(a, b)
    # returns a float from 100-0, NOT 1-0
