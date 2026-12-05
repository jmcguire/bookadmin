from ninja import Schema


class ProcessedDataBase(Schema):
    external_id: str = ""
    revision: int = 0


class ProcessedWorkData(ProcessedDataBase):
    title: str = ""
    author_id: str = ""
    description: str = ""
    first_published_date: str | None = None
    first_published_year: int | None = None
    first_published_century: int | None = None
    language: str = ""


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
    nationality: list[str] = []
    language: list[str] = []
    identifiers: dict = {}


class ProcessedEditionData(ProcessedDataBase):
    title: str = ""
    description: str | None = None
    translator: str | None = None
    introduction_by: str | None = None
    year_published: int | None = None
    publisher: str | None = None
    pages: int | None = None
    work: str | None = None
    language: str | None = None
    identifiers: dict[str, list[str]] = {}
    subtitle: str | None = None
