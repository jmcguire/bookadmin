from ninja import Schema


class ProcessedCatalogType(Schema):
    external_id: str = ""
    revision: int = 0


class ProcessedWorkData(ProcessedCatalogType):
    title: str = ""
    author_id: str = ""
    description: str = ""
    first_published_date: str | None = None
    first_published_year: int | None = None
    first_published_century: int | None = None
    language: str = ""


class ProcessedAuthorData(ProcessedCatalogType):
    name: str = ""
    given_name: str = ""
    family_name: str = ""
    bio: str = ""
    birthday: str | None = None
    birthyear: int | None = None
    century_active: int | None = None
    deathday: str | None = None
    names: list[str] = []
    nationality: list[str] = []
    language: list[str] = []
    identifiers: dict = {}


class ProcessedEditionData(ProcessedCatalogType):
    title: str = ""
    description: str = ""
    translator: str = ""
    introduction_by: str = ""
    year_published: int | None = None
    publisher: str = ""
    pages: int | None = None
    work: str = ""
    language: str = ""
    identifiers: dict[str, list[str]] = {}
    subtitle: str = ""
