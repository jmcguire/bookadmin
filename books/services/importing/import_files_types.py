from pathlib import Path

from django.conf import settings
from ninja import Schema

from books.common import FileProvider


class ImportFileType(Schema):
    directory: Path
    provider: FileProvider

    def relative_filename(self, file: str) -> str:
        return f"{self.provider}/{file}"


IMPORTFILETYPES = [
    ImportFileType(directory=settings.DOWNLOAD_DIR / file_provider.value, provider=file_provider)
    for file_provider in FileProvider
]
