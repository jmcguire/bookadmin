from django.test import SimpleTestCase

from pipeline.common import ContributorRole
from pipeline.controllers.processing.processor_open_library_edition import (
    OpenLibraryEditionProcessor,
)
from pipeline.models.processed_data_schemas import ProcessedContributorIDWhere

EDITION_JSON = {
    "key": "external_id",
    "authors": [{"key": "author1"}],
    "title": "Life and fate",
    "languages": [{"key": "/languages/eng"}],
    "publish_date": "2006",
    "works": [{"key": "/works/OL157104W"}],
    "type": {"key": "/type/edition"},
    "isbn_10": ["1590172019"],
    "contributors": [
        {"role": "Translator", "name": "author2"},
        {"role": "unmapped_role", "name": "author3"},
    ],
    "translation_of": "Жизнь и судьба",
    "translated_from": [{"key": "/languages/rus"}],
    "latest_revision": 16,
    "revision": 16,
}


class TestProcessOpenLibraryEdition(SimpleTestCase):
    def test_add_authors_and_roles_correctly(self):
        processor = OpenLibraryEditionProcessor()

        result = processor.convert(EDITION_JSON)

        assert result is not None
        assert result.external_id == "external_id"

        assert len(result.identifiers["isbn13"]) == 1
        assert result.identifiers["isbn13"][0] == "9781590172018"

        assert result.contributors is not None
        assert len(result.contributors) == 2

        assert result.contributors[0].key.id == "author1"
        assert result.contributors[0].key.where == ProcessedContributorIDWhere.OPENLIBRARY
        assert result.contributors[0].role == ContributorRole.AUTHOR
        assert result.contributors[1].name == "author2"
        assert result.contributors[1].role == ContributorRole.TRANSLATOR
