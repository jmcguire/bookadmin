import pytest
from django.test import SimpleTestCase

from pipeline.common import ContributorRole
from pipeline.controllers.processing.processor_onix import OnixProcessor

FILENAME = "pipeline/tests/sample_onix_product.xml"


class TestProcessOpenLibraryEdition(SimpleTestCase):
    @pytest.fixture(autouse=True)
    def setup_file(self):
        self.processor = OnixProcessor()

        with open(FILENAME, "r", encoding="utf-8") as f:
            self.contents = f.read()

    def test_load_edition(self):
        edition = self.processor.get_edition(self.contents)

        assert edition is not None

        assert len(edition.identifiers["isbn13"]) == 1
        assert edition.identifiers["isbn13"][0] == "9780816016358"
        assert edition.langs[0] == "eng"
        assert edition.year_for_matching == 1987
        assert edition.title == "British English, A to Zed"

    def test_load_work(self):
        work = self.processor.get_work(self.contents)

        assert work is not None

        assert work.title == "British English, A to Zed"
        assert work.first_published_year == 1987

    def test_load_authors(self):
        authors = self.processor.get_authors(self.contents)

        assert len(authors) == 1

        assert authors[0].family_name == "Schur"
        assert authors[0].forced_role == ContributorRole.AUTHOR
