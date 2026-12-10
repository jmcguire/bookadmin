from pathlib import Path

import structlog
from django.conf import settings
from ninja import Schema

from books.common import FileProvider
from books.models import ProvenanceImport

from ...results.results_files import FileList, FileListItem
from ...results.results_imports import ProvenanceImportOut

logger = structlog.get_logger(__name__)


class FileListController:
    def __init__(self):
        pass

    def list_all(self) -> FileList:
        # list of imports, for collating
        imp_hash = {}
        for imp in ProvenanceImport.objects.all():
            imp_hash[imp.relative_filename()] = imp

        files = []
        for provider, directory in IMPORTFILETYPES.items():
            if not directory.is_dir():
                logger.warning("provider doesn't have a directory", provider=provider)
                continue

            for file in directory.iterdir():
                if not file.is_file():
                    continue

                possible_imp = imp_hash.get(provider + "/" + file.name, None)

                files.append(
                    FileListItem(
                        file=file.name,
                        provider=provider,
                        imp=ProvenanceImportOut.model_validate(possible_imp)
                        if possible_imp is not None
                        else None,
                        size=file.stat().st_size,
                    )
                )

        return FileList(files=files)

    def get_one(self, provider: FileProvider, filename: str) -> FileListItem | None:
        if provider not in IMPORTFILETYPES:
            logger.error("provider doesn't have a directory", provider=provider)
            return None

        provider_directory = IMPORTFILETYPES[provider]
        file: Path = (provider_directory / filename).resolve()

        if not file.is_file():
            logger.error(
                "file doesn't exist, or isn't a file",
                provider=provider,
                filename=filename,
                file=file,
            )
            return None

        if file.parent.parent != settings.DOWNLOAD_DIR:
            logger.error("file in wrong directory", provider=provider, filename=filename, file=file)
            return None

        possible_imp = ProvenanceImport.objects.filter(filename=file).first()

        return FileListItem(
            file=file.name,
            provider=provider,
            imp=ProvenanceImportOut.model_validate(possible_imp)
            if possible_imp is not None
            else None,
            size=file.stat().st_size,
        )


IMPORTFILETYPES = {
    file_provider: settings.DOWNLOAD_DIR / file_provider.value for file_provider in FileProvider
}
