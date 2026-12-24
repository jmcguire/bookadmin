from catalog.models import CatalogEdition
from pipeline.common import normalize_for_matching
from pipeline.models import DecisionEdition

from .common import get_median_length_string, median
from .decision_controller_base import DecisionControllerBase


class DecisionEditionController(DecisionControllerBase[CatalogEdition, DecisionEdition]):
    catalog_model = CatalogEdition
    decision_model = DecisionEdition

    def get_process_data_from_catalog(self, catalog_record: CatalogEdition):
        return catalog_record.identities.values_list("processed_edition__data", flat=True)

    def get_catalog_records_by_import(self, import_id: int):
        return (
            self.catalog_model.objects.filter(
                identities__processed_edition__provenance_record__provenance_import_id=import_id
            )
            .distinct()
            .prefetch_related("langs")
            .iterator(chunk_size=2_000)
        )

    def create_decision(self, process_records_data: list[dict]) -> dict:
        titles: list[str] = []
        subtitles: list[str] = []
        description: str = ""
        years_published: list[int] = []
        pageses: list[int] = []
        langs: set[str] = set()

        for record in process_records_data:
            if record["title"]:
                titles.append(record["title"])
            if record["subtitle"]:
                subtitles.append(record["subtitle"])
            if record["description"] and len(record["description"]) > len(description):
                description = record["description"]
            if record["pages"]:
                pageses.append(record["pages"])
            if record["year_published"]:
                years_published.append(record["year_published"])

            if record["langs"]:
                langs.update(record["langs"])

        title = get_median_length_string(titles) if titles else ""
        year = median(years_published)

        # update langs

        return {
            "title": title,
            "subtitle": get_median_length_string(subtitles),
            "description": description,
            "years_published": year,
            "pages": median(pageses),
            "year_for_matching": year,
            "name_for_matching": normalize_for_matching(title),
            "langs": list(langs),
        }
