from django.test import SimpleTestCase

from pipeline.common import ContributorRole
from pipeline.controllers.processing.processor_open_library_work import OpenLibraryWorkProcessor
from pipeline.models.processed_data_schemas import ProcessedContributorIDWhere

WORK_JSON = {
    "title": "Жизнь и судьба",
    "key": "external_id",
    "authors": [
        {"author": {"key": "author1"}, "type": {"key": "/type/author_role"}},
        {"author": {"key": "author2"}, "type": "/type/author_role"},
        {"author": {"key": "author3"}, "role": "Ed. and Tr."},
        {"author": {"key": "author4"}, "role": "unmapped role"},
    ],
    "latest_revision": 2,
    "revision": 2,
}


class TestProcessOpenLibraryWork(SimpleTestCase):
    def test_add_authors_and_roles_correctly(self):
        processor = OpenLibraryWorkProcessor()

        result = processor.convert(WORK_JSON)

        assert result is not None
        assert result.external_id == "external_id"

        assert result.contributors is not None
        assert len(result.contributors) == 4

        assert result.contributors[0].key.id == "author1"
        assert result.contributors[0].key.where == ProcessedContributorIDWhere.OPENLIBRARY
        assert result.contributors[0].role == ContributorRole.AUTHOR
        assert result.contributors[1].key.id == "author2"
        assert result.contributors[0].key.where == ProcessedContributorIDWhere.OPENLIBRARY
        assert result.contributors[1].role == ContributorRole.AUTHOR
        assert result.contributors[2].key.id == "author3"
        assert result.contributors[0].key.where == ProcessedContributorIDWhere.OPENLIBRARY
        assert result.contributors[2].role == ContributorRole.TRANSLATOR
        assert result.contributors[3].key.id == "author4"
        assert result.contributors[0].key.where == ProcessedContributorIDWhere.OPENLIBRARY
        assert result.contributors[3].role == ContributorRole.AUTHOR
