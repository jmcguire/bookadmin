from ninja import ModelSchema

from books.models import CatalogAuthor, CatalogEdition, CatalogWork


class CatalogAuthorRecordResult(ModelSchema):
    class Meta:
        model = CatalogAuthor
        fields = [
            "id",
            "given_name",
            "family_name",
            "sort_name",
            "print_name",
            "birthday",
            "birthyear",
            "deathday",
            "deathyear",
            "century_active",
            "bio",
            "created_at",
            "updated_at",
        ]

    # todo: count contributions


class CatalogWorkRecordResult(ModelSchema):
    class Meta:
        model = CatalogWork
        fields = [
            "id",
            "title",
            "description",
            "first_published_date",
            "first_published_year",
            "first_published_century",
            "created_at",
            "updated_at",
        ]

    # todo: editions, contributors


class CatalogEditionRecordResult(ModelSchema):
    class Meta:
        model = CatalogEdition
        fields = [
            "id",
            "title",
            "description",
            "year_published",
            "pages",
            "created_at",
            "updated_at",
        ]

    # todo: work, contributors
