from datetime import date
from enum import StrEnum

import isbnlib
import structlog
from lxml import etree

from books.models import ProcessedEdition, ProvenanceEdition, ProvenanceWhole
from books.models.processed_data_schemas import ProcessedAuthorData, ProcessedEditionData

from .common import ThreeDates
from .processor_base import NullProcessor, ProcessCatalogType, ProcessorFactory

logger = structlog.get_logger(__name__)


class ContributorRoles(StrEnum):
    Author = "A01"
    Translator = "B06"
    Introduction = "A23"


class OnixProcessorFactory(ProcessorFactory):
    def __init__(self):
        pass

    def create_author_processor(self) -> ProcessCatalogType:
        return NullProcessor()

    def create_edition_processor(self) -> ProcessCatalogType:
        return NullProcessor()

    def create_work_processor(self) -> ProcessCatalogType:
        return NullProcessor()

    def create_whole_processor(self) -> ProcessCatalogType:
        return OnixWholeProcessor()


class OnixWholeProcessor(ProcessCatalogType):
    def __init__(self):
        pass

    # onix editions have edition and author data
    def process(self, id: int) -> bool:
        provenance = ProvenanceWhole.objects.get(pk=id)
        if not provenance:
            logger.warning("edition provenance not found", id=id)
            return False

        if not "xml" not in provenance.unprocessed_data:
            logger.warning("xml data wasn't stored correctly", id=id)
            return False

        # authors_data = self.get_author(provenance.unprocessed_data["xml"], provenance)
        # authors_processed =
        # for contribution, author in authors_data.each():

        data = self.get_edition(provenance.unprocessed_data["xml"])
        if not data:
            logger.warning("unable to convert edition provenance data", id=id)
            return False

        ProcessedEdition.objects.update_or_create(
            provenance_edition=provenance,
            defaults={"data": data.model_dump(), "record_title": data.title},
        )

        return True

    def get_edition(self, product_xml: str) -> ProcessedEditionData | None:
        product = etree.fromstring(product_xml)

        title = product.findtext("Title/TitleText")
        if title is None:
            return None

        # reference = product.findtext("RecordReference")

        # https://home.bic-media.com/onix_info/2-1-4/codelists/onix-codelist-5.htm
        # todo get LLCN, JP e-code (for digital things from japan without isbns)
        isbn13 = product.findtext("ProductIdentifier[ProductIDType='15']/IDValue")
        if not isbn13:
            # this is actually GTIN13, but it should be the same
            isbn13 = product.findtext("ProductIdentifier[ProductIDType='03']/IDValue")
        if not isbn13:
            isbn10 = product.findtext("ProductIdentifier[ProductIDType='02']/IDValue")
            isbn13 = isbnlib.to_isbn13(isbn10)
        identifiers: dict[str, list[str]]
        identifiers = {"isbn13": [isbn13]}

        series = product.findtext("Series/TitleOfSeries")
        series_no = product.findtext("Series/NumberWithinSeries")

        # lang_orig = product.findtext("Language[LanguageRole='01']/LanguageCode")
        lang = product.findtext("Language[LanguageRole='02']/LanguageCode")

        # covers = product.xpath("MediaFile[(MediaFileTypeCode='04' or MediaFileTypeCode='06') and MediaFileLinkTypeCode='01']/MediaFileLink/text()")

        publisher = product.findtext("Publisher/PublisherName")
        imprint = product.findtext("Imprint/ImprintName")
        if imprint:
            publisher = imprint

        # country = product.findtext("CountryOfPublication")

        year = convert_date(product.findtext("PublicationDate")).year

        # first_published = product.findtext("YearFirstPublished")

        edition = ProcessedEditionData()

        edition.title = title
        edition.description = f"Series: {series}, #{series_no}" if series else None
        edition.translator = None
        edition.introduction_by = None
        edition.year_published = year
        edition.publisher = publisher
        edition.pages = None
        edition.language = lang
        edition.identifiers = identifiers
        edition.subtitle = None

        return edition

    def get_author(
        self, product_xml: str, provenance: ProvenanceEdition
    ) -> dict[str, ProcessedAuthorData | None]:
        product = etree.fromstring(product_xml)

        authors: dict[str, ProcessedAuthorData | None] = {
            "original_author": None,
            "translator_author": None,
            "introduction_author": None,
        }

        for contributor in product.findall("Contributor"):
            roles = [e.text for e in contributor.findall("ContributorRole") if e.text is not None]

            if not any(x in roles for x in ContributorRoles):
                continue

            name = contributor.findtext("PersonName")
            first_name = contributor.findtext("NamesBeforeKey")
            last_name = contributor.findtext("KeyNames")
            if name is None or first_name is None or last_name is None:
                continue

            birthdates = convert_date(contributor.findtext("PersonDate[PersonDateRole='007']/Date"))
            deathdays = convert_date(contributor.findtext("PersonDate[PersonDateRole='008']/Date"))

            bio = contributor.findtext("BiographicalNote")
            morebio = contributor.findtext("ContributorDescription")
            affiliation = contributor.findtext("ProfessionalAffiliation/Affiliation")
            affiliation_position = contributor.findtext(
                "ProfessionalAffiliation/ProfessionalPosition"
            )
            website = contributor.findtext("Website/WebsiteLink")

            wholebio = "\n\n".join(
                x for x in (bio, morebio, affiliation, affiliation_position, website) if x
            )

            author = ProcessedAuthorData()

            author.name = name
            author.given_name = first_name
            author.family_name = last_name
            author.bio = wholebio
            author.birthday = birthdates.thedate
            author.birthyear = birthdates.year
            author.century_active = birthdates.century
            author.deathday = deathdays.thedate
            author.deathyear = deathdays.year
            author.nationality = []
            author.language = []
            author.identifiers = {}

            # processed_author = ProcessedAuthor.objects.update_or_create(
            #    provenance_whole=provenance,
            #    defaults={"data": author.model_dump(), "record_title": author.name},
            # )

            # if ContributorRoles.Author in roles:
            #    authors["original_author"] = processed_author
            # elif ContributorRoles.Translator in roles:
            #    authors["translator_author"] = processed_author
            # elif ContributorRoles.Introduction in roles:
            #    authors["introduction_author"] = processed_author

        return authors


def convert_date(datein: str | None) -> ThreeDates:
    if datein is None:
        return ThreeDates(
            thedate=None,
            year=None,
            century=None,
        )

    # it's either YYYYMMDD, YYYYMM, or YYYY

    try:
        converteddate = date.strptime(datein, "%Y%m%d")
        return ThreeDates(
            thedate=converteddate.isoformat(),
            year=converteddate.year,
            century=(converteddate.year // 100) + 1,
        )
    except ValueError:
        pass

    year = int(datein[0:4])
    if year:
        return ThreeDates(
            thedate=None,
            year=year,
            century=(year // 100) + 1,
        )

    return ThreeDates(
        thedate=None,
        year=None,
        century=None,
    )
