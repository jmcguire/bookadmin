from django.test import SimpleTestCase

from pipeline.models import ProvenanceImport


class ProvenanceImportTest(SimpleTestCase):
    def test_final_filename_success(self) -> None:
        imp = ProvenanceImport(
            filename="/Users/justin/Code/foolscap/downloads/openlibrary/medium_editions.txt.gz",
        )
        self.assertEqual(imp.final_filename(), "medium_editions.txt.gz")

    def test_final_filename_failed(self) -> None:
        imp = ProvenanceImport(
            filename="medium_editions.txt.gz",
        )
        self.assertEqual(imp.final_filename(), "")

    def test_relative_filename_success(self) -> None:
        imp = ProvenanceImport(
            provider="openlibrary",
            filename="/Users/justin/Code/foolscap/downloads/openlibrary/medium_editions.txt.gz",
        )
        self.assertEqual(imp.relative_filename(), "openlibrary/medium_editions.txt.gz")
