import structlog
from django.shortcuts import get_object_or_404
from ninja import NinjaAPI
from ninja.errors import HttpError

from books.common import FileProvider, bound_subroutine_name
from books.models import ProvenanceImport

from .file_importer import FileImporter
from .file_importer_onix import FileImporterOnix
from .file_importer_open_library import FileImporterOpenLibrary
from .file_list_controller import FileListController
from .results import FileImportResults, FileList, FileListItem, ImportsList, ProvenanceImportOut

import_api = NinjaAPI()


@import_api.get("", response=ImportsList)
@bound_subroutine_name("api")
def get_imports(request):
    imports = ProvenanceImport.objects.all()

    logger = structlog.get_logger(__name__)
    logger.info("get_imports", count=len(imports))

    if not imports:
        raise HttpError(404, "no imports found")

    return ImportsList(imports=imports)


@import_api.get("import/{import_id}", response=ProvenanceImportOut)
@bound_subroutine_name("api")
def get_import(request, import_id: int):
    imp = get_object_or_404(ProvenanceImport, pk=import_id)
    return imp


@import_api.get("files", response=FileList)
@bound_subroutine_name("api")
def get_files(request):
    file_list_controller = FileListController()
    file_list = file_list_controller.list_all()

    if not file_list.files:
        raise HttpError(404, "no files found")

    return file_list


@import_api.get("files/{provider}/{filename}", response=FileListItem)
@bound_subroutine_name("api")
def get_file(request, provider: FileProvider, filename: str):
    file_list_controller = FileListController()
    file = file_list_controller.get_one(provider, filename)

    if not file:
        raise HttpError(404, "file not found")

    return file


@import_api.post("files/{provider}/{filename}", response=FileImportResults)
@bound_subroutine_name("api")
def import_file(request, provider: FileProvider, filename: str):
    fileimporter: FileImporter
    match provider:
        case FileProvider.OPENLIBRARY:
            fileimporter = FileImporterOpenLibrary()
        case FileProvider.ONIX:
            fileimporter = FileImporterOnix()

    if not fileimporter.load_file(provider, filename):
        raise HttpError(400, "could not load file")

    if not fileimporter.import_contents():
        raise HttpError(400, "import failed")

    return FileImportResults(
        import_id=fileimporter.imp.id if fileimporter.imp else 0,
        file_stats=fileimporter.file_stats(),
        import_stats=fileimporter.imp.stats() if fileimporter.imp else {},
    )
