from catalog.models import CatalogWork
from pipeline.common import normalize_for_matching
from pipeline.models import DecisionWork

from .common import get_best_date, get_median_length_string
from .decision_controller_base import DecisionControllerBase


class DecisionWorkController(DecisionControllerBase[CatalogWork, DecisionWork]):
    catalog_model = CatalogWork
    decision_model = DecisionWork

    def get_process_data_from_catalog(self, catalog_record: CatalogWork):
        return catalog_record.identities.values_list("processed_work__data", flat=True)

    def get_catalog_records_by_import(self, import_id: int):
        return (
            self.catalog_model.objects.filter(
                identities__processed_work__provenance_record__provenance_import_id=import_id
            )
            .distinct()
            .iterator()
        )

    def create_decision(self, process_records_data: list[dict]) -> dict:
        titles: list[str] = []
        description: str = ""
        first_published_dates: list[str] = []
        first_published_years: list[int] = []
        first_published_centuries: list[int] = []

        for record in process_records_data:
            if record["title"]:
                titles.append(record["title"])
            if record["description"] and len(record["description"]) > len(description):
                description = record["description"]
            if record["first_published_date"]:
                first_published_dates.append(record["first_published_date"])
            if record["first_published_year"]:
                first_published_years.append(record["first_published_year"])
            if record["first_published_century"]:
                first_published_centuries.append(record["first_published_century"])

        date_series = get_best_date(
            first_published_dates, first_published_years, first_published_centuries
        )
        title = get_median_length_string(titles) if titles else ""

        return {
            "title": title,
            "description": description,
            "first_published_date": date_series.isodate,
            "first_published_year": date_series.year,
            "first_published_century": date_series.century,
            "year_for_matching": date_series.year_for_matching,
            "name_for_matching": normalize_for_matching(title),
        }
