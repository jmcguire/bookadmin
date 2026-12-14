import structlog
from django.shortcuts import get_object_or_404
from ninja import NinjaAPI
from ninja.errors import HttpError
from structlog.contextvars import bind_contextvars

from books.common import bound_subroutine_name
from books.controllers.identitymapping.all_types_controller import AllTypesController
from books.controllers.identitymapping.identity_controller_base import IdentifyResults
from books.controllers.processing.common import get_process_controller_by_imp
from books.models import ProvenanceImport
from books.results.results_imports import (
    ImportsList,
    ProvenanceImportDetailResult,
)
from books.results.results_processed import ProcessingStats

logger = structlog.get_logger(__name__)

import_api = NinjaAPI()


@import_api.post("{import_id}:identify", response=IdentifyResults)
@bound_subroutine_name("api")
def identify_import(request, import_id: int):
    bind_contextvars(import_id=import_id)

    get_object_or_404(ProvenanceImport, pk=import_id)
    identity_controller = AllTypesController()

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


@import_api.get("", response=ImportsList)
@bound_subroutine_name("api")
def get_imports(request):
    imports = ProvenanceImport.objects.all()

    logger = structlog.get_logger(__name__)
    logger.info("get_imports", count=len(imports))

    if not imports:
        raise HttpError(404, "no imports found")

    return {"imports": imports}
