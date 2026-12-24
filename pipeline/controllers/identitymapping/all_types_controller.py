from pipeline.results.results_identity import IdentifyResults

from .author_controller import AuthorController
from .edition_controller import EditionController
from .identity_controller_base import IdentityControllerBase
from .work_controller import WorkController


class IdentifyAllTypesController:
    def __init__(self) -> None:
        self.controllers: list[IdentityControllerBase] = [
            AuthorController(),
            WorkController(),
            EditionController(),
        ]

    def identify_all(self) -> IdentifyResults:
        results = IdentifyResults()

        for controller in self.controllers:
            temp_results = controller.identify_all()
            for attr in IdentifyResults.model_fields:
                setattr(results, attr, getattr(results, attr) + getattr(temp_results, attr))

        return results

    def identify_by_import(self, import_id: int) -> IdentifyResults:
        results = IdentifyResults()

        for controller in self.controllers:
            temp_results = controller.identify_by_import(import_id)
            for attr in IdentifyResults.model_fields:
                setattr(results, attr, getattr(results, attr) + getattr(temp_results, attr))

        return results
