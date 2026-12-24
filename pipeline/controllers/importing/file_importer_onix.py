from typing import BinaryIO

import structlog
from django.db import DatabaseError, transaction
from lxml import etree

from pipeline.common import DataFormat, FileProvider, ProvenanceRecordType
from pipeline.models import ProvenanceImport, ProvenanceRecord

from .file_importer import FileImporter

logger = structlog.get_logger(__name__)


class FileImporterOnix(FileImporter):
    def __init__(self) -> None:
        super().__init__(FileProvider.ONIX)

    def _load_file_contents(self, f: BinaryIO) -> list[etree._Element]:
        tree = etree.parse(f)
        return tree.getroot().findall("Product")

    def import_contents(self):
        if not self.contents:
            return False

        try:
            with transaction.atomic():
                imp = ProvenanceImport.objects.create(
                    filename=str(self.filename), provider=self.provider.value
                )

                for product in self.contents:
                    id = product.findtext("RecordReference")
                    if not id:
                        logger.warning("product has no RecordReference")
                        self.stats.failed += 1
                        continue

                    if ProvenanceRecord.objects.filter(external_id=id).exists():
                        self.stats.already_exists += 1
                        continue

                    data = etree.tostring(product, encoding="unicode")
                    ProvenanceRecord.objects.create(
                        external_id=id,
                        provenance_import=imp,
                        record_type=ProvenanceRecordType.PRODUCT,
                        data_format=DataFormat.XML,
                        unprocessed_data=data,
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
