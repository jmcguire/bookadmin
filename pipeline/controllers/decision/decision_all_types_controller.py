from pipeline.results.results_decision import DecisionResults

from .decision_author_controller import DecisionAuthorController
from .decision_controller_base import DecisionControllerBase
from .decision_edition_controller import DecisionEditionController
from .decision_work_controller import DecisionWorkController


class DecisionAllTypesController:
    def __init__(self) -> None:
        self.controllers: list[DecisionControllerBase] = [
            DecisionAuthorController(),
            DecisionWorkController(),
            DecisionEditionController(),
        ]

    def decide_all(self) -> DecisionResults:
        results = DecisionResults()

        for controller in self.controllers:
            temp_results = controller.decide_all()
            for attr in DecisionResults.model_fields:
                setattr(results, attr, getattr(results, attr) + getattr(temp_results, attr))

        return results

    def decide_by_import(self, import_id: int) -> DecisionResults:
        results = DecisionResults()

        for controller in self.controllers:
            temp_results = controller.decide_by_import(import_id)
            for attr in DecisionResults.model_fields:
                setattr(results, attr, getattr(results, attr) + getattr(temp_results, attr))

        return results
