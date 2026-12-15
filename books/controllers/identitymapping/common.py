import structlog
from django.core.exceptions import ObjectDoesNotExist
from rapidfuzz import fuzz

from books.models import (
    CatalogAuthor,
    ExternalIDtoProcessAuthor,
    ProcessedAuthor,
)
from books.models.processed_data_schemas import ProcessedContributor, ProcessedContributorIDWhere

logger = structlog.get_logger(__name__)


def get_author_from_contributor_record(contributor: ProcessedContributor) -> CatalogAuthor | None:
    if contributor.key is not None:
        key = contributor.key

        try:
            match key.where:
                case ProcessedContributorIDWhere.OPENLIBRARY:
                    processed_id = "openlibrary:" + key.id
                    return ExternalIDtoProcessAuthor.objects.get(
                        pk=processed_id
                    ).processed_author.identity.catalog_author
                case ProcessedContributorIDWhere.PROCESSEDRECORD:
                    return ProcessedAuthor.objects.get(pk=key.id).identity.catalog_author
        except ObjectDoesNotExist:
            return None

    elif contributor.name is not None:
        matches = CatalogAuthor.objects.match_any_name(contributor.name)

        count = matches.count()
        if count > 1:
            logger.warning(
                "found multiple authors for a contributor", name=contributor.name, count=count
            )

        return matches.first()

    else:
        return None


def similarity_on_normalized_strings(a: str, b: str) -> float:
    # assuming these are already normalized titles
    return fuzz.token_set_ratio(a, b)
