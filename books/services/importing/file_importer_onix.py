from typing import BinaryIO

import structlog
from django.db import DatabaseError, transaction
from lxml import etree

from books.common import FileProvider
from books.models import (
    ProvenanceEdition,
    ProvenanceImport,
)

from .file_importer import FileImporter

logger = structlog.get_logger(__name__)


class FileImporterOnix(FileImporter):
    def __init__(self) -> None:
        super().__init__(FileProvider.onix)

    def _load_file_contents(self, f: BinaryIO) -> list[etree._Element]:
        tree = etree.parse(f)
        return tree.getroot().findall("Product")

    def import_contents(self):
        if not self.contents:
            return False

        try:
            with transaction.atomic():
                imp = ProvenanceImport.objects.create(
                    filename=self.filename, provider=self.provider.value
                )

                for product in self.contents:
                    id = product.findtext("RecordReference")
                    if not id:
                        self.stats.failed += 1
                        continue

                    if ProvenanceEdition.objects.filter(external_id=id, revision=1).exists():
                        self.stats.already_exists += 1
                        continue

                    data = etree.tostring(product, encoding="unicode")
                    ProvenanceEdition.objects.create(
                        external_id=id,
                        revision=1,
                        unprocessed_data={"xml": data},
                        provenance_import=imp,
                    )

                    self.stats.success += 1

                    product.clear()

                imp.results = self.file_stats().model_dump()
                imp.save()

                self.imp = imp

        except DatabaseError, ValueError:
            logger.exception("loading failed")
            return False

        return True
