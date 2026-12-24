from abc import ABC, abstractmethod

import structlog
from django.core.exceptions import ValidationError
from django.db import DatabaseError, DataError, IntegrityError
from structlog.contextvars import bound_contextvars

from catalog.models import (
    CatalogAuthor,
    CatalogEdition,
    CatalogWork,
)
from pipeline.models import (
    DecisionAuthor,
    DecisionEdition,
    DecisionWork,
)
from pipeline.results.results_decision import DecisionResult, DecisionResults

logger = structlog.get_logger(__name__)


class DecisionControllerBase[
    T: CatalogEdition | CatalogAuthor | CatalogWork,
    U: DecisionWork | DecisionEdition | DecisionAuthor,
](ABC):
    catalog_model: type[T]
    decision_model: type[U]

    # abstract methods

    @abstractmethod
    def create_decision(self, process_records_data: list[dict]) -> dict:
        pass

    @abstractmethod
    def get_process_data_from_catalog(self, catalog_record: T):
        pass

    @abstractmethod
    def get_catalog_records_by_import(self, import_id: int):
        pass

    # non-abstract methods

    def __init__(self):
        pass

    def decide_all(self) -> DecisionResults:
        results = DecisionResults()

        for catalog_record in self.catalog_model.objects.all():
            with bound_contextvars(catalog_record=catalog_record):
                try:
                    result = self.decide_single(catalog_record)
                    field: str = result.name
                    setattr(results, field, getattr(results, field, 0) + 1)
                except ValueError, DatabaseError:
                    logger.exception("decision failed")
                    results.error += 1

        return results

    def decide_by_import(self, import_id: int) -> DecisionResults:
        results = DecisionResults()

        for catalog_record in self.get_catalog_records_by_import(import_id):
            with bound_contextvars(catalog_record=catalog_record):
                try:
                    result = self.decide_single(catalog_record)
                    field = result.name
                    setattr(results, field, getattr(results, field) + 1)
                except ValueError, DatabaseError:
                    logger.exception("decision failed")
                    results.error += 1

        return results

    def decide_single(self, catalog_record: T) -> DecisionResult:
        process_records = self.get_process_data_from_catalog(catalog_record)

        decision = self.create_decision(process_records)

        # need to kmow if we're creating a new one, updating one, or keeping it
        decision_record = getattr(catalog_record, "decision", None)
        if decision_record is None:
            self.decision_model.objects.create(
                overrides={},
                decision=decision,
                catalog_record=catalog_record,
            )
            if not self.apply_decision(decision, catalog_record):
                return DecisionResult.error
            return DecisionResult.created

        if decision_record.decision == decision:
            return DecisionResult.kept

        decision_record.decision = decision
        if not self.apply_decision(decision, catalog_record):
            return DecisionResult.error
        return DecisionResult.updated

    def apply_decision(self, decision: dict, catalog_record: T) -> bool:
        try:
            for k, v in decision.items():
                if k == "langs":
                    catalog_record.add_langs(list(v))
                elif k == "nationalities":
                    catalog_record.add_nationalities(list(v))
                else:
                    setattr(catalog_record, k, v)

            catalog_record.full_clean()
            catalog_record.save()

            return True

        except AttributeError, TypeError, ValueError, ValidationError, IntegrityError, DataError:
            logger.exception(
                "failed to update catalog record",
                decision=decision,
                catalog_record_id=catalog_record.id,
            )
            catalog_record.refresh_from_db()
            # todo: we're not refreshing/rollingback nationalities and langs here
            return False
