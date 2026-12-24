import gzip
from pathlib import Path

import pytest

from pipeline.controllers.importing.file_importer_open_library import FileImporterOpenLibrary

# careful with the tab-delimiters
AUTHOR = '/type/author	/authors/OL2962563A	10	2026-02-11T14:41:35.758335	{"name":"Василий Семёнович Гроссман","birth_date":"1905","death_date":"1964","personal_name":"Vasiliĭ Semenovich Grossman","type":{"key":"/type/author"},"key":"/authors/OL2962563A","latest_revision":10,"revision":10}'
EDITION = '/type/edition	/books/OL3406992M	16	2025-10-03T15:36:35.673239	{"key":"/books/OL3406992M","authors":[{"key":"/authors/OL2962563A"}],"title":"Life and fate","languages":[{"key":"/languages/eng"}],"publish_date":"2006","works":[{"key":"/works/OL157104W"}],"type":{"key":"/type/edition"},"isbn_10":["1590172019"],"contributors":[{"role":"Translator","name":"Robert Chandler"}],"translation_of":"Жизнь и судьба","translated_from":[{"key":"/languages/rus"}],"latest_revision":16,"revision":16}'
WORK = '/type/work	/works/OL157104W	20	2026-09-04T11:26:51.795361	{"title":"Жизнь и судьба","first_publish_date":"1980","key":"/works/OL157104W","authors":[{"author":{"key":"/authors/OL2962563A"},"type":{"key":"/type/author_role"}}],"type":{"key":"/type/work"},"latest_revision":20,"revision":20}'


class TestFileImporterOpenLibrary:
    @pytest.fixture(autouse=True)
    def setup_basics(self, tmp_path, settings):
        self.provider = "openlibrary"
        Path(tmp_path / self.provider).mkdir()
        settings.DOWNLOAD_DIR = tmp_path
        self.directory = tmp_path
        self.importer = FileImporterOpenLibrary()

    def test_load_missing_file(self):
        assert self.importer.load_file(self.provider, "missing.txt") is False

    def test_load_dangerous_file(self):
        assert self.importer.load_file(self.provider, "/etc/passwd") is False

    def test_load_zipped_file(self):
        file = self.directory / self.provider / "openlibrarymixed.txt.gz"

        with gzip.open(file, "wt") as f:
            f.write(f"{AUTHOR}\n{EDITION}\n{WORK}\n")

        assert self.importer.load_file(self.provider, file) is True
        assert self.importer.stats.lines == 3
        assert self.importer.stats.size == file.stat().st_size

    def test_load_regular_file(self):
        file = self.directory / self.provider / "openlibrarymixed.txt"

        file.write_text(f"{AUTHOR}\n{EDITION}\n{WORK}\n")

        assert self.importer.load_file(self.provider, file) is True
        assert self.importer.stats.lines == 3
        assert self.importer.stats.size == file.stat().st_size

    def test_import_contents(self):
        assert True
