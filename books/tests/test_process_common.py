from django.test import SimpleTestCase

from books.controllers.processing.common import get_three_dates, normalize_for_matching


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
        ]

        for case in cases:
            self.assertEqual(get_three_dates(str(case["input"])).year, case["expected_year"])
