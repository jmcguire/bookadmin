from enum import StrEnum

from ninja import Schema

from pipeline.common import ContributorRole


class ProcessedDataBase(Schema):
    external_id: str = ""
    revision: int = 0
    name_for_matching: str = ""
    year_for_matching: int | None = None


class ProcessedWorkData(ProcessedDataBase):
    title: str = ""
    description: str = ""
    first_published_date: str | None = None
    first_published_year: int | None = None
    first_published_century: int | None = None
    contributors: list[ProcessedContributor] = []


class ProcessedAuthorData(ProcessedDataBase):
    name: str = ""
    given_name: str = ""
    family_name: str = ""
    bio: str = ""
    birthday: str | None = None
    birthyear: int | None = None
    century_active: int | None = None
    deathday: str | None = None
    deathyear: int | None = None
    identifiers: dict = {}
    nationality: list[str] = []
    # sometimes authors are marked for a specific role for any contribution
    forced_role: ContributorRole | None = None


class ProcessedEditionData(ProcessedDataBase):
    title: str = ""
    description: str | None = None
    year_published: int | None = None
    publisher: str | None = None
    pages: int | None = None
    work: str | None = None  # todo: use ProcessedContributorID
    identifiers: dict[str, list[str]] = {}
    subtitle: str | None = None
    contributors: list[ProcessedContributor] = []
    langs: list[str] = []
    translation_of_normalized: str | None = None


class ProcessedContributor(Schema):
    role: ContributorRole
    key: ProcessedContributorID | None = None
    name: str | None = None


class ProcessedContributorID(Schema):
    where: ProcessedContributorIDWhere
    id: str


class ProcessedContributorIDWhere(StrEnum):
    OPENLIBRARY = "openlibrary"
    PROCESSEDRECORD = "processed_record"
