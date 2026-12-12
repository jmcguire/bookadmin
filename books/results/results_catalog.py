from datetime import date

from ninja import Schema


class CatalogAuthorRecordResult(Schema):
    id: int
    sort_name: str
    birthday: date | None
    birthyear: int | None
    century_active: int | None
    # todo: count contributions


class CatalogAuthorRecordDetailResult(Schema):
    id: int
    given_name: str | None
    family_name: str
    sort_name: str
    print_name: str
    birthday: date | None
    birthyear: int | None
    deathday: date | None
    deathyear: int | None
    century_active: int | None
    bio: str | None
    # todo: contributions, count processed


class CatalogWorkRecordResult(Schema):
    id: int
    title: str
    first_published_date: date | None
    first_published_year: int | None
    first_published_century: int | None


class CatalogWorkRecordDetailResult(Schema):
    id: int
    title: str
    description: str | None
    first_published_date: date | None
    first_published_year: int | None
    first_published_century: int | None

    # todo: editions, contributors, count processed


class CatalogEditionRecordResult(Schema):
    id: int
    title: str
    year_published: int | None


class CatalogEditionRecordDetailResult(Schema):
    id: int
    title: str
    description: str | None
    year_published: int | None
    pages: int | None
    # todo: work, contributors, count processed
