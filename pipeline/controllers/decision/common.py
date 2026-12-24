from datetime import date

from pipeline.common import DateSeries, century_to_year, year_to_century


# get the middle date of the most specific date we have, and create the ThreeDates from that
def get_best_date(
    first_published_dates: list[str],
    first_published_years: list[int],
    first_published_centuries: list[int],
) -> DateSeries:
    if first_published_dates:
        middle_date = sorted(first_published_dates)[len(first_published_dates) // 2]
        d = date.fromisoformat(middle_date)
        return DateSeries(
            isodate=middle_date,
            year=d.year,
            century=(d.year // 100) + 1,
            year_for_matching=d.year,
        )
    elif first_published_years:
        middle_year = sorted(first_published_years)[len(first_published_years) // 2]
        return DateSeries(
            isodate=None,
            year=middle_year,
            century=year_to_century(middle_year),
            year_for_matching=middle_year,
        )
    elif first_published_centuries:
        middle_century = sorted(first_published_centuries)[len(first_published_centuries) // 2]
        return DateSeries(
            isodate=None,
            year=None,
            century=middle_century,
            year_for_matching=century_to_year(middle_century),
        )
    else:
        return DateSeries()


def get_median_length_string(strs: list[str]) -> str | None:
    if not strs:
        return None
    return sorted(strs, key=len)[len(strs) // 2]


def median(nums: list[int]) -> int | None:
    if not nums:
        return None
    return sorted(nums)[len(nums) // 2]
