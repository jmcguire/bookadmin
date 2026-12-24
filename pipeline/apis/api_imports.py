import structlog
from django.shortcuts import get_object_or_404
from ninja import NinjaAPI, Query
from ninja.pagination import paginate
from structlog.contextvars import bind_contextvars

from pipeline.api_helpers.import_helpers import ImportsFilter, ImportSort
from pipeline.common import bound_subroutine_name
from pipeline.controllers.decision.decision_all_types_controller import DecisionAllTypesController
from pipeline.controllers.identitymapping.all_types_controller import IdentifyAllTypesController
from pipeline.controllers.identitymapping.identity_controller_base import IdentifyResults
from pipeline.controllers.processing.common import get_process_controller_by_imp
from pipeline.models import ProvenanceImport
from pipeline.results.results_decision import DecisionResults
from pipeline.results.results_imports import (
    ProvenanceImportDetailResult,
    ProvenanceImportResult,
)
from pipeline.results.results_processed import ProcessingStats

logger = structlog.get_logger(__name__)

import_api = NinjaAPI()


@import_api.post("{import_id}:decide", response=DecisionResults)
@bound_subroutine_name("api")
def decision_import(request, import_id: int):
    bind_contextvars(import_id=import_id)

    get_object_or_404(ProvenanceImport, pk=import_id)
    decision_controller = DecisionAllTypesController()

    return decision_controller.decide_by_import(import_id)


@import_api.post("{import_id}:identify", response=IdentifyResults)
@bound_subroutine_name("api")
def identify_import(request, import_id: int):
    bind_contextvars(import_id=import_id)

    get_object_or_404(ProvenanceImport, pk=import_id)
    identity_controller = IdentifyAllTypesController()

    return identity_controller.identify_by_import(import_id)


@import_api.post("{import_id}:process", response=ProcessingStats)
@bound_subroutine_name("api")
def process_import(request, import_id: int):
    bind_contextvars(import_id=import_id)

    imp = get_object_or_404(ProvenanceImport, pk=import_id)
    processor = get_process_controller_by_imp(imp)

    return processor.from_imp(imp)


@import_api.get("{import_id}", response=ProvenanceImportDetailResult)
@bound_subroutine_name("api")
def get_import(request, import_id: int):
    imp = get_object_or_404(ProvenanceImport, pk=import_id)
    return imp


@import_api.get("", response=list[ProvenanceImportResult])
@paginate
@bound_subroutine_name("api")
def list_imports(request, filters: Query[ImportsFilter], sort: ImportSort = "-id"):
    return ProvenanceImport.objects.filter(filters.get_filter_expression()).order_by(sort, "-id")
