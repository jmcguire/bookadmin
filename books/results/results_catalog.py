from datetime import date

from ninja import Field, Schema

from books.models import CatalogAuthor, CatalogEdition, CatalogWork


class ContributorResult(Schema):
    id: int
    title: str
    role: str


class CatalogAuthorRecordResult(Schema):
    id: int
    sort_name: str
    birthday: date | None
    birthyear: int | None
    century_active: int | None
    num_sources: int | None = None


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
    work_contributions: list[ContributorResult]
    edition_contributions: list[ContributorResult]
    processed_records: list[ProcessedRecordsSmallResult]
    nationalities: list[str]

    @staticmethod
    def resolve_work_contributions(obj: CatalogAuthor) -> list[ContributorResult]:
        return [
            ContributorResult(
                id=c.catalog_work_id,
                title=c.catalog_work.title,
                role=c.role,
            )
            for c in obj.work_contributions.select_related("catalog_work").all()
        ]

    @staticmethod
    def resolve_edition_contributions(obj: CatalogAuthor) -> list[ContributorResult]:
        return [
            ContributorResult(
                id=c.catalog_edition_id,
                title=c.catalog_edition.title,
                role=c.role,
            )
            for c in obj.edition_contributions.select_related("catalog_edition").all()
        ]

    @staticmethod
    def resolve_processed_records(obj: CatalogAuthor) -> list[ProcessedRecordsSmallResult]:
        return [
            ProcessedRecordsSmallResult(
                id=identity.processed_author_id,
                record_title=identity.processed_author.record_title,
            )
            for identity in obj.identities.select_related("processed_author").all()
        ]

    @staticmethod
    def resolve_nationalities(obj: CatalogAuthor) -> list[str]:
        return list(obj.nationalities.values_list("nation", flat=True))


class CatalogWorkRecordResult(Schema):
    id: int
    title: str
    first_published_date: date | None
    first_published_year: int | None
    first_published_century: int | None
    num_sources: int | None = None


class CatalogWorkRecordDetailResult(Schema):
    id: int
    title: str
    description: str | None
    first_published_date: date | None
    first_published_year: int | None
    first_published_century: int | None
    contributors: list[ContributorResult]
    processed_records: list[ProcessedRecordsSmallResult]
    editions: list[CatalogEditionRecordResult]

    @staticmethod
    def resolve_contributors(obj: CatalogWork) -> list[ContributorResult]:
        return [
            ContributorResult(
                id=contributor.catalog_author_id,
                title=contributor.catalog_author.print_name,
                role=contributor.role,
            )
            for contributor in obj.contributors.select_related("catalog_author").all()
        ]

    @staticmethod
    def resolve_processed_records(obj: CatalogWork) -> list[ProcessedRecordsSmallResult]:
        return [
            ProcessedRecordsSmallResult(
                id=identity.processed_work_id,
                record_title=identity.processed_work.record_title,
            )
            for identity in obj.identities.select_related("processed_work").all()
        ]

    @staticmethod
    def resolve_editions(obj: CatalogWork) -> list[CatalogEditionRecordResult]:
        return [
            CatalogEditionRecordResult(
                id=edition.id,
                title=edition.title,
                year_published=edition.year_published,
            )
            for edition in obj.editions.all()
        ]


class CatalogEditionRecordResult(Schema):
    id: int
    title: str
    year_published: int | None
    num_sources: int | None = None


class CatalogEditionRecordDetailResult(Schema):
    id: int
    title: str
    subtitle: str | None
    description: str | None
    year_published: int | None
    pages: int | None
    contributors: list[ContributorResult]
    processed_records: list[ProcessedRecordsSmallResult]
    work: CatalogWorkRecordResult | None
    langs: list[str]

    @staticmethod
    def resolve_contributors(obj: CatalogEdition) -> list[ContributorResult]:
        return [
            ContributorResult(
                id=contributor.catalog_author_id,
                title=contributor.catalog_author.print_name,
                role=contributor.role,
            )
            for contributor in obj.contributors.select_related("catalog_author").all()
        ]

    @staticmethod
    def resolve_processed_records(obj: CatalogEdition) -> list[ProcessedRecordsSmallResult]:
        return [
            ProcessedRecordsSmallResult(
                id=identity.processed_edition_id,
                record_title=identity.processed_edition.record_title,
            )
            for identity in obj.identities.select_related("processed_edition").all()
        ]

    @staticmethod
    def resolve_work(obj: CatalogEdition) -> CatalogWorkRecordResult | None:
        if not obj.work:
            return None

        return CatalogWorkRecordResult(
            id=obj.work.id,
            title=obj.work.title,
            first_published_date=obj.work.first_published_date,
            first_published_year=obj.work.first_published_year,
            first_published_century=obj.work.first_published_century,
        )

    @staticmethod
    def resolve_langs(obj: CatalogEdition) -> list[str]:
        return list(obj.langs.values_list("lang", flat=True))


class ProcessedRecordsSmallResult(Schema):
    id: int
    record_title: str
