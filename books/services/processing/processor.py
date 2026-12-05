from books.common import CatalogType
from books.models import ProvenanceAuthor, ProvenanceEdition, ProvenanceWhole, ProvenanceWork
from books.services.processing.processor_base import ProcessorFactory
from books.services.processing.results import ProcessingStats


class Processor:
    def __init__(self, processor_factory: ProcessorFactory):
        self.process_author = processor_factory.create_author_processor()
        self.process_edition = processor_factory.create_edition_processor()
        self.process_work = processor_factory.create_work_processor()
        self.process_whole = processor_factory.create_whole_processor()

    def from_imp(self, import_id: int) -> ProcessingStats:
        stats = ProcessingStats()

        for catalogtype in CatalogType:
            results = self.from_type_from_import(import_id, catalogtype)
            stats.success += results.success
            stats.failure += results.failure

        return stats

    def from_type_from_import(self, import_id: int, catalogtype: CatalogType) -> ProcessingStats:
        stats = ProcessingStats()

        match catalogtype:
            case CatalogType.AUTHOR:
                for id in ProvenanceAuthor.objects.ids_by_import(import_id):
                    if self.process_author.process(int(id)):
                        stats.success += 1
                    else:
                        stats.failure += 1
            case CatalogType.EDITION:
                for id in ProvenanceEdition.objects.ids_by_import(import_id):
                    if self.process_edition.process(int(id)):
                        stats.success += 1
                    else:
                        stats.failure += 1
            case CatalogType.WORK:
                for id in ProvenanceWork.objects.ids_by_import(import_id):
                    if self.process_work.process(int(id)):
                        stats.success += 1
                    else:
                        stats.failure += 1
            case CatalogType.WHOLE:
                for id in ProvenanceWhole.objects.ids_by_import(import_id):
                    if self.process_whole.process(int(id)):
                        stats.success += 1
                    else:
                        stats.failure += 1

        return stats

    def from_single(self, catalogtype: CatalogType, id: int) -> ProcessingStats:
        result = False
        match catalogtype:
            case CatalogType.AUTHOR:
                result = self.process_author.process(id)
            case CatalogType.EDITION:
                result = self.process_edition.process(id)
            case CatalogType.WORK:
                result = self.process_work.process(id)
            case CatalogType.WHOLE:
                result = self.process_whole.process(id)

        stats = ProcessingStats()
        if result:
            stats.success += 1
        else:
            stats.failure += 1
        return stats
