from ninja import NinjaAPI
from ninja.errors import HttpError
from ninja.pagination import paginate

from pipeline.common import FileProvider, bound_subroutine_name
from pipeline.controllers.importing.file_importer import FileImporter
from pipeline.controllers.importing.file_importer_onix import FileImporterOnix
from pipeline.controllers.importing.file_importer_open_library import FileImporterOpenLibrary
from pipeline.controllers.importing.file_list_controller import FileController

from ..results.results_files import (
    FileImportResults,
    FileListItem,
)

file_api = NinjaAPI()


@file_api.post("{provider}/{filename}:import", response=FileImportResults)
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


@file_api.get("{provider}/{filename}", response=FileListItem)
@bound_subroutine_name("api")
def get_file(request, provider: FileProvider, filename: str):
    file_list_controller = FileController()
    file = file_list_controller.get_one(provider, filename)

    if not file:
        raise HttpError(404, "file not found")

    return file


@file_api.get("", response=list[FileListItem])
@paginate
@bound_subroutine_name("api")
def get_files(request):
    file_list_controller = FileController()
    file_list = file_list_controller.list_all()

    if not file_list:
        raise HttpError(404, "no files found")

    return file_list
