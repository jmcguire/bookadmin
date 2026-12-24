from pathlib import Path

import pytest

# careful with the tab-delimiters
AUTHOR = '/type/author	/authors/OL2962563A	10	2026-02-11T14:41:35.758335	{"name":"Василий Семёнович Гроссман","birth_date":"1905","death_date":"1964","personal_name":"Vasiliĭ Semenovich Grossman","type":{"key":"/type/author"},"key":"/authors/OL2962563A","latest_revision":10,"revision":10}'
EDITION = '/type/edition	/books/OL3406992M	16	2025-10-03T15:36:35.673239	{"key":"/books/OL3406992M","authors":[{"key":"/authors/OL2962563A"}],"title":"Life and fate","languages":[{"key":"/languages/eng"}],"publish_date":"2006","works":[{"key":"/works/OL157104W"}],"type":{"key":"/type/edition"},"isbn_10":["1590172019"],"contributors":[{"role":"Translator","name":"Robert Chandler"}],"translation_of":"Жизнь и судьба","translated_from":[{"key":"/languages/rus"}],"latest_revision":16,"revision":16}'
WORK = '/type/work	/works/OL157104W	20	2026-09-04T11:26:51.795361	{"title":"Жизнь и судьба","first_publish_date":"1980","key":"/works/OL157104W","authors":[{"author":{"key":"/authors/OL2962563A"},"type":{"key":"/type/author_role"}}],"type":{"key":"/type/work"},"latest_revision":20,"revision":20}'


@pytest.mark.django_db
class TestIntegrationWorkflow:
    @pytest.fixture(autouse=True)
    def setup_file(self, tmp_path, settings):
        self.provider = "openlibrary"
        self.filename = "mixed.txt"

        settings.DOWNLOAD_DIR = tmp_path
        Path(tmp_path / self.provider).mkdir()

        file = tmp_path / self.provider / self.filename
        file.write_text(f"{AUTHOR}\n{EDITION}\n{WORK}\n")

    def test_workflow(self, client):
        response = client.post(f"/pipeline/api/files/{self.provider}/{self.filename}:import")
        assert response.status_code == 200
        assert response.json()["file_stats"]["success"] == 3

        import_id = response.json()["import_id"]

        response = client.post(f"/pipeline/api/imports/{import_id}:process")
        assert response.status_code == 200
        assert response.json()["success"] == 3

        response = client.post(f"/pipeline/api/imports/{import_id}:identify")
        assert response.status_code == 200
        assert response.json()["new_to_new"] == 3

        response = client.post(f"/pipeline/api/imports/{import_id}:decide")
        assert response.status_code == 200
        assert response.json()["created"] == 3

        response = client.get("/pipeline/api/catalog/authors")
        assert response.status_code == 200
        assert len(response.json()["items"]) == 1

        response = client.get("/pipeline/api/catalog/works")
        assert response.status_code == 200
        assert len(response.json()["items"]) == 1

        response = client.get("/pipeline/api/catalog/editions")
        assert response.status_code == 200
        assert len(response.json()["items"]) == 1
