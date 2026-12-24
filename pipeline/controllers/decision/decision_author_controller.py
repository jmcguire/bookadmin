from catalog.models import CatalogAuthor
from pipeline.common import normalize_for_matching
from pipeline.models import DecisionAuthor

from .common import get_best_date, get_median_length_string
from .decision_controller_base import DecisionControllerBase


class DecisionAuthorController(DecisionControllerBase[CatalogAuthor, DecisionAuthor]):
    catalog_model = CatalogAuthor
    decision_model = DecisionAuthor

    def get_process_data_from_catalog(self, catalog_record: CatalogAuthor):
        return catalog_record.identities.values_list("processed_author__data", flat=True)

    def get_catalog_records_by_import(self, import_id: int):
        return (
            self.catalog_model.objects.filter(
                identities__processed_author__provenance_record__provenance_import_id=import_id
            )
            .distinct()
            .prefetch_related("nationalities")
            .iterator(chunk_size=2_000)
        )

    def create_decision(self, process_records_data: list[dict]) -> dict:
        given_names: list[str] = []
        family_names: list[str] = []
        birthdays: list[str] = []
        birthyears: list[int] = []
        deathdays: list[str] = []
        deathyears: list[int] = []
        century_actives: list[int] = []
        bio: str = ""
        nationalities: set[str] = set()

        for record in process_records_data:
            if record["given_name"]:
                given_names.append(record["given_name"])
            if record["family_name"]:
                family_names.append(record["family_name"])
            if record["birthday"]:
                birthdays.append(record["birthday"])
            if record["birthyear"]:
                birthyears.append(record["birthyear"])
            if record["deathday"]:
                deathdays.append(record["deathday"])
            if record["deathyear"]:
                deathyears.append(record["deathyear"])
            if record["century_active"]:
                century_actives.append(record["century_active"])

            if record["bio"] and len(record["bio"]) > len(bio):
                bio = record["bio"]

            if record.get("nationalities", []):
                nationalities.update(record["nationalities"])

        birth_date_series = get_best_date(birthdays, birthyears, century_actives)
        death_date_series = get_best_date(deathdays, deathyears, [])

        # todo: it is a poor choice to treat given_name and family_name as seperable entities
        given_name = get_median_length_string(given_names) if given_names else ""
        family_name = get_median_length_string(family_names) if family_names else ""
        name = ""
        if family_name:
            name = f"{given_name} {family_name}"
        else:
            name = given_name

        # todo: add all nationalities to DB, remove any from DB that aren't in this list

        return {
            "given_name": given_name,
            "family_name": family_name,
            "birthday": birth_date_series.isodate,
            "birthyear": birth_date_series.year,
            "deathday": death_date_series.isodate,
            "deathyear": death_date_series.year,
            "century_active": birth_date_series.century,
            "bio": bio,
            "year_for_matching": birth_date_series.year_for_matching,
            "name_for_matching": normalize_for_matching(name),
            "nationalities": list(nationalities),
        }
