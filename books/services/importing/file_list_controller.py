from books.models import ProvenanceImport

from .import_files_types import IMPORTFILETYPES
from .results import FileList, FileListItem, ProvenanceImportOut


class FileListController:
    def __init__(self):
        pass

    def list_all(self) -> FileList:
        # list of imports, for collating
        imp_hash = {}
        for imp in ProvenanceImport.objects.all():
            imp_hash[imp.filename] = imp

        files = []
        for import_file_type in IMPORTFILETYPES:
            if not import_file_type.directory.is_dir():
                continue

            for file in import_file_type.directory.iterdir():
                if not file.is_file():
                    continue

                possible_imp = imp_hash.get(import_file_type.relative_filename(file.name))

                files.append(
                    FileListItem(
                        file=file.name,
                        provider=import_file_type.provider,
                        imp=ProvenanceImportOut.model_validate(possible_imp)
                        if possible_imp is not None
                        else None,
                    )
                )

        return FileList(files=files)
