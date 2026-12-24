import pytest

from pipeline.controllers.decision.common import get_best_date, get_median_length_string
from pipeline.controllers.decision.decision_author_controller import DecisionAuthorController
from pipeline.controllers.decision.decision_edition_controller import DecisionEditionController
from pipeline.controllers.decision.decision_work_controller import DecisionWorkController


class TestDecision:
    def test_decision_author(self):
        assert True

    def test_get_median_length_string(self):
        cases = [
            {"input": ["a", "bbb", "cc"], "expected": "cc"},
            {"input": ["a"], "expected": "a"},
            {"input": ["a", "bb"], "expected": "bb"},
        ]

        for case in cases:
            assert get_median_length_string(case["input"]) == case["expected"]

    def test_get_best_date_with_full_dates(self):
        input = [
            "2001-01-01",
            "2001-02-01",
            "2001-01-02",
        ]

        best_date = get_best_date(input, [], [])

        assert best_date.isodate == "2001-01-02"
        assert best_date.year == 2001

    def test_get_best_date_with_years(self):
        input = [2001, 2010, 2002]

        best_date = get_best_date([], input, [])

        assert best_date.isodate == None
        assert best_date.year == 2002

    def test_decide_author(self):
        records_data = [
            {
                "given_name": "David",
                "family_name": "b",
                "birthday": "1980-01-01",
                "birthyear": None,
                "deathday": None,
                "deathyear": None,
                "century_active": None,
                "bio": "bigger",
                "nationalities": ["uk"],
            },
            {
                "given_name": "Dave",
                "family_name": "b",
                "birthday": None,
                "birthyear": 1982,
                "deathday": "2020-01-01",
                "deathyear": None,
                "century_active": None,
                "bio": "big",
                "nationalities": ["uk"],
            },
            {
                "given_name": "Davigeous",
                "family_name": "b",
                "birthday": None,
                "birthyear": None,
                "deathday": None,
                "deathyear": 2222,
                "century_active": None,
                "bio": "biggest",
                "nationalities": ["ger"],
            },
        ]

        expected = {
            "given_name": "David",
            "family_name": "b",
            "birthday": "1980-01-01",
            "birthyear": 1980,
            "deathday": "2020-01-01",
            "deathyear": 2020,
            "century_active": 20,
            "bio": "biggest",
            "year_for_matching": 1980,
            "name_for_matching": "david b",
            "nationalities": {"uk", "ger"},
        }

        decision = DecisionAuthorController()
        result = decision.create_decision(records_data)

        assert result == expected

    def test_decide_work(self):
        records_data = [
            {
                "title": "A",
                "description": "small",
                "first_published_date": "1900-01-01",
                "first_published_year": None,
                "first_published_century": None,
            },
            {
                "title": "AA",
                "description": "medium",
                "first_published_date": None,
                "first_published_year": 2020,
                "first_published_century": None,
            },
            {
                "title": "AAA",
                "description": "biggest",
                "first_published_date": None,
                "first_published_year": None,
                "first_published_century": 10,
            },
        ]
        expected = {
            "title": "AA",
            "description": "biggest",
            "first_published_date": "1900-01-01",
            "first_published_year": 1900,
            "first_published_century": 20,
            "year_for_matching": 1900,
            "name_for_matching": "aa",
        }

        decision = DecisionWorkController()
        result = decision.create_decision(records_data)

        assert result == expected

    def test_decide_edition(self):
        records_data = [
            {
                "title": "aaaa",
                "subtitle": "a",
                "description": None,
                "year_published": 2010,
                "pages": 111,
                "langs": {"en"},
            },
            {
                "title": "bbb",
                "subtitle": "bbb",
                "description": "same",
                "year_published": 2011,
                "pages": 222,
                "langs": None,
            },
            {
                "title": "cc",
                "subtitle": "cc",
                "description": "same",
                "year_published": 2012,
                "pages": 222,
                "langs": {"sp"},
            },
        ]
        expected = {
            "title": "bbb",
            "subtitle": "cc",
            "description": "same",
            "years_published": 2011,
            "pages": 222,
            "year_for_matching": 2011,
            "name_for_matching": "bbb",
            "langs": {"en", "sp"},
        }

        decision = DecisionEditionController()
        result = decision.create_decision(records_data)

        assert result == expected
