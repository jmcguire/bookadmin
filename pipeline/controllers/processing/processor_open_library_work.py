import re

import structlog

from catalog.common import ContributorRole
from pipeline.common import DateSeries, normalize_for_matching
from pipeline.models import ProcessedWork, ProvenanceRecord
from pipeline.models.processed_data_schemas import (
    ProcessedContributor,
    ProcessedContributorID,
    ProcessedContributorIDWhere,
    ProcessedWorkData,
)

from .common import (
    contributor_roles_map,
    get_three_dates_from_openlibrary_data,
)
from .processor_open_library_base import OpenLibraryTypeProcessorBase

logger = structlog.get_logger(__name__)


class OpenLibraryWorkProcessor(OpenLibraryTypeProcessorBase):
    def process(self, provenance_record: ProvenanceRecord, json_data: dict) -> bool:

        data = self.convert(json_data)
        if not data:
            logger.warning("unable to convert work provenance data", id=id)
            return False

        ProcessedWork.objects.update_or_create(
            provenance_record=provenance_record,
            defaults={"data": data.model_dump(), "record_title": data.title},
        )

        return True

    def convert(self, work_json: dict) -> ProcessedWorkData | None:
        # https://github.com/internetarchive/openlibrary-client/blob/master/olclient/schemata/work.schema.json
        if not work_json:
            return None

        work = ProcessedWorkData()
        try:
            work.external_id = work_json["key"]
            work.revision = work_json["revision"]
            work.title = work_json["title"]
            work.name_for_matching = normalize_for_matching(work_json["title"])
        except KeyError, IndexError, TypeError:
            return None

        try:
            date_series: DateSeries = get_three_dates_from_openlibrary_data(
                work_json["first_publish_date"]
            )
            work.first_published_date = date_series.isodate
            work.first_published_year = date_series.year
            work.first_published_century = date_series.century
            work.year_for_matching = date_series.year_for_matching
        except KeyError:
            pass

        try:
            if work_json["description"]["type"] == "/type/text":
                work.description = work_json["description"]["value"]
        except KeyError, IndexError, TypeError:
            pass

        for author in work_json.get("authors", []):
            # technically role is in author["type"]["key"], but it is always "/type/author_role"
            # (or in author["type"], which isn't allowed by schema, but i've seen it)
            external_id = author["author"]["key"]
            our_role = ContributorRole.AUTHOR
            if "role" in author:
                # i don't know what percentage of authors have roles
                role_text = re.sub(r"[^\w\s]", "", author["role"]).lower()
                if role_text in contributor_roles_map:
                    our_role = contributor_roles_map[role_text]

            work.contributors.append(
                ProcessedContributor(
                    role=our_role,
                    key=ProcessedContributorID(
                        where=ProcessedContributorIDWhere.OPENLIBRARY, id=external_id
                    ),
                )
            )

        return work
