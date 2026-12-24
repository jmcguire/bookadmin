from django.test import SimpleTestCase

from pipeline.common import normalize_for_matching
from pipeline.controllers.processing.common import (
    get_three_dates_from_openlibrary_data,
)


class ProcessCommonTest(SimpleTestCase):
    def test_normalize(self):
        cases = [
            {"input": "", "expected": ""},
            {"input": "asdf", "expected": "asdf"},
            {"input": "An t-Iliad.", "expected": "an t iliad"},
            {
                "input": "Василий Семёнович Гроссман",
                "expected": "василии семенович гроссман",
            },  # russian
            {"input": "Ὅμηρος", "expected": "ομηροσ"},  # greek
        ]

        for case in cases:
            self.assertEqual(normalize_for_matching(case["input"]), case["expected"])

    def test_three_dates(self):
        # not a complete set of possible dates, just a representative sample of popular formats
        cases = [
            {"input": "01 3 1998", "expected_year": 1998},
            {"input": "01 Sept 2009", "expected_year": 2009},
            {"input": "01-10-2009", "expected_year": 2009},
            {"input": "01.01.2009", "expected_year": 2009},
            {"input": "01/12/2008", "expected_year": 2008},
            {"input": "11 agustus 2009", "expected_year": 2009},
            {"input": "11/2007", "expected_year": 2007},
            {"input": "September 28, 2006", "expected_year": 2006},
            {"input": "May 18, 2006", "expected_year": 2006},
            {"input": "January 2002", "expected_year": 2002},
            {"input": "1805", "expected_year": 1805},
            {"input": "1905", "expected_year": 1905},
            {"input": "17 Jul 1951", "expected_year": 1951},
            {"input": "1825", "expected_year": 1825},
            {"input": "11 Oct 1936", "expected_year": 1936},
            {"input": "1945-12-31", "expected_year": 1945},
            {"input": "13 February 1945", "expected_year": 1945},
            {"input": "1785", "expected_year": 1785},
            {"input": "11 July 1930", "expected_year": 1930},
            {"input": "14 cent.", "expected_year": 1301},
            {"input": "active 17 century", "expected_year": 1601},
            {"input": "17th/18 cent.", "expected_year": 1701},
            {"input": "17/18th cent.", "expected_year": 1701},
            {"input": "17th cent.", "expected_year": 1601},
            {"input": "fl. 4th cent. B.C.", "expected_year": -400},
            {"input": "15th cent.", "expected_year": 1401},
            {"input": "5th cent. B. C.", "expected_year": -500},
            {"input": "4th or 3rd cent. B. C.", "expected_year": -300},
            {"input": "1st cent.", "expected_year": 1},
            {"input": "1st cent. B.C.", "expected_year": -100},
            {"input": "21st century", "expected_year": 2001},
            {"input": "active 73 B.C.", "expected_year": -73},
            {"input": "approximately 19 B.C.", "expected_year": -19},
            {"input": "42 B.C.", "expected_year": -42},
            {"input": "6 B.C.", "expected_year": -6},
        ]

        for case in cases:
            self.assertEqual(
                get_three_dates_from_openlibrary_data(str(case["input"])).year_for_matching,
                case["expected_year"],
            )
