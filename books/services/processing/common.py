from ninja import Schema


class ThreeDates(Schema):
    thedate: str | None = None
    year: int | None = None
    century: int | None = None
