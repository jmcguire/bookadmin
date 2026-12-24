from datetime import date

import isbnlib
import structlog
from lxml import etree

from catalog.common import ContributorRole
from pipeline.common import DateSeries
from pipeline.models import ProcessedAuthor, ProcessedEdition, ProcessedWork, ProvenanceRecord
from pipeline.models.processed_data_schemas import (
    ProcessedAuthorData,
    ProcessedContributor,
    ProcessedContributorID,
    ProcessedContributorIDWhere,
    ProcessedEditionData,
    ProcessedWorkData,
)

from ...common import normalize_for_matching
from .processor_base import ProcessorBase

logger = structlog.get_logger(__name__)


# https://ns.editeur.org/onix/en/17
contributor_code_to_role = {
    "A01": ContributorRole.AUTHOR,  # By (author)
    "A02": ContributorRole.AUTHOR,  # With
    "A03": ContributorRole.AUTHOR,  # Screenplay by
    "A07": ContributorRole.ARTIST,  # By (artist)
    "A08": ContributorRole.PHOTOGRAPHER,  # By (photographer)
    "A11": ContributorRole.GRAPHIC,  # Designed by
    "A12": ContributorRole.ILLUSTRATOR,  # Illustrated by
    "A13": ContributorRole.PHOTOGRAPHER,  # Photographs by
    "A15": ContributorRole.PREFACE,  # Preface by
    "A16": ContributorRole.PROLOGUE,  # Prologue by
    "A19": ContributorRole.AFTERWORD,  # Afterword by
    "A21": ContributorRole.COMMENTARY,  # Commentaries by
    "A22": ContributorRole.EPILOGUE,  # Epilogue by
    "A23": ContributorRole.FOREWARD,  # Foreword by
    "A24": ContributorRole.INTRODUCTION,  # Introduction by
    "A26": ContributorRole.AUTHOR,  # Memoir by
    "A29": ContributorRole.INTRODUCTION,  # Introduction and notes by
    "A32": ContributorRole.AUTHOR,  # Contributions by
    "A35": ContributorRole.ILLUSTRATOR,  # Drawings by
    "A36": ContributorRole.COVER,  # Cover design or artwork by
    "A38": ContributorRole.AUTHOR,  # Original author
    "A39": ContributorRole.ILLUSTRATOR,  # Maps by
    "A45": ContributorRole.AUTHOR,  # Comic script by
    "A46": ContributorRole.ARTIST,  # Inker
    "A47": ContributorRole.ARTIST,  # Colorist
    "A48": ContributorRole.ARTIST,  # Letterer
    "A49": ContributorRole.COVER,  # Cover inker
    "A50": ContributorRole.COVER,  # Cover colorist
    "A56": ContributorRole.COVER,  # Cover graphic design by
    "B01": ContributorRole.EDITOR,  # Edited by
    "B02": ContributorRole.ADAPTOR,  # Revised by
    "B03": ContributorRole.ADAPTOR,  # Retold by
    "B04": ContributorRole.ADAPTOR,  # Abridged by
    "B05": ContributorRole.ADAPTOR,  # Adapted by
    "B06": ContributorRole.TRANSLATOR,  # Translated by
    "B07": ContributorRole.ADAPTOR,  # As told by
    "B08": ContributorRole.TRANSLATOR,  # Translated with commentary by
    "B09": ContributorRole.EDITOR,  # Series edited by
    "B10": ContributorRole.EDITOR,  # Edited and translated by
    "B11": ContributorRole.EDITOR,  # Editor-in-chief
    "B12": ContributorRole.EDITOR,  # Guest editor
    "B13": ContributorRole.EDITOR,  # Volume editor
    "B14": ContributorRole.EDITOR,  # Editorial board member
    "B15": ContributorRole.EDITOR,  # Editorial coordination by
    "B16": ContributorRole.EDITOR,  # Managing editor
    "B19": ContributorRole.EDITOR,  # Associate editor
    "B20": ContributorRole.EDITOR,  # Consultant editor
    "B21": ContributorRole.EDITOR,  # General editor
    "B24": ContributorRole.EDITOR,  # Literary editor
    "B26": ContributorRole.EDITOR,  # Technical editor
    "B29": ContributorRole.EDITOR,  # Scientific editor
    "B31": ContributorRole.EDITOR,  # Original editor
    "B32": ContributorRole.TRANSLATOR,  # Translation revised by
    "B36": ContributorRole.ADAPTOR,  # Text modernized or updated by
    "B99": ContributorRole.ADAPTOR,  # Other adaptation by
}

# https://help.edelweiss.plus/wp-content/uploads/2016/08/ONIX_Books_Product_2.1_rev.03.pdf


class OnixProcessor(ProcessorBase):
    def process(self, provenance_record: ProvenanceRecord) -> bool:
        if not "xml" not in provenance_record.unprocessed_data:
            logger.warning("xml data wasn't stored correctly", id=id)
            return False

        authors_data = self.get_authors(provenance_record.unprocessed_data)
        edition_data = self.get_edition(provenance_record.unprocessed_data)
        work_data = self.get_work(provenance_record.unprocessed_data)

        if not authors_data or not edition_data or not work_data:
            logger.error("unable to convert edition provenance data", id=id)
            return False

        contributors: list[ProcessedContributor] = []

        for author_data in authors_data:
            author, _ = ProcessedAuthor.objects.update_or_create(
                provenance_record=provenance_record,
                record_title=author_data.name,
                defaults={"data": author_data.model_dump()},
            )
            contributors.append(
                ProcessedContributor(
                    role=author_data.forced_role
                    if author_data.forced_role
                    else ContributorRole.OTHER,
                    key=ProcessedContributorID(
                        where=ProcessedContributorIDWhere.PROCESSEDRECORD, id=str(author.id)
                    ),
                )
            )

        edition_data.contributors = contributors

        process_work, _ = ProcessedWork.objects.update_or_create(
            provenance_record=provenance_record,
            record_title=work_data.title,
            defaults={"data": work_data.model_dump()},
        )

        edition_data.work = f"processed:{process_work.id}"

        ProcessedEdition.objects.update_or_create(
            provenance_record=provenance_record,
            record_title=edition_data.title,
            defaults={"data": edition_data.model_dump()},
        )

        return True

    def get_edition(self, product_xml: str) -> ProcessedEditionData | None:
        product = etree.fromstring(product_xml)
        edition = ProcessedEditionData()

        title = product.findtext("Title/TitleText")
        if title is None:
            return None
        edition.title = title
        edition.name_for_matching = normalize_for_matching(title)

        # https://home.bic-media.com/onix_info/2-1-4/codelists/onix-codelist-5.htm
        # todo get LLCN, JP e-code (for digital things from japan without isbns)
        isbn13 = product.findtext("ProductIdentifier[ProductIDType='15']/IDValue")
        if not isbn13:
            # this is actually GTIN13, but it should be the same
            isbn13 = product.findtext("ProductIdentifier[ProductIDType='03']/IDValue")
        if not isbn13:
            isbn10 = product.findtext("ProductIdentifier[ProductIDType='02']/IDValue")
            isbn13 = isbnlib.to_isbn13(isbn10)
        edition.identifiers = {"isbn13": [isbn13]}

        edition.description = product.findtext("OtherText/Text")

        # series = product.findtext("Series/TitleOfSeries")
        # series_no = product.findtext("Series/NumberWithinSeries")
        # edition.description += f"\n\nSeries: {series}, #{series_no}" if series else ""

        # https://ns.editeur.org/onix/en/22
        lang = product.findtext("Language[LanguageRole='01']/LanguageCode")
        if lang:
            edition.langs = [lang]

        publisher = product.findtext("Publisher/PublisherName")
        imprint = product.findtext("Imprint/ImprintName")
        edition.publisher = f"{publisher}: {imprint}"

        edition.year_published = edition.year_for_matching = convert_date(
            product.findtext("PublicationDate")
        ).year

        pages = product.findtext("NumberOfPages")
        if pages:
            edition.pages = int(pages)

        # covers = product.xpath("MediaFile[(MediaFileTypeCode='04' or MediaFileTypeCode='06') and MediaFileLinkTypeCode='01']/MediaFileLink/text()")
        # country = product.findtext("CountryOfPublication")

        return edition

    def get_authors(self, product_xml) -> list[ProcessedAuthorData]:
        product = etree.fromstring(product_xml)

        authors: list[ProcessedAuthorData] = []

        for contributor in product.findall("Contributor"):
            author = ProcessedAuthorData()

            name = contributor.findtext("PersonName")
            if name is None:
                name = contributor.findtext("PersonNameInverted")
                if not name:
                    continue
                author.family_name, author.given_name = name.split(",", 1)
            else:
                author.given_name, author.family_name = name.split(" ", 1)

            author.name = name
            author.family_name = author.family_name.strip()
            author.given_name = author.given_name.strip()
            author.name_for_matching = normalize_for_matching(name)

            # author.given_name = contributor.findtext("NamesBeforeKey", default=author.name)
            # author.family_name = contributor.findtext("KeyNames", default="")

            birthdates = convert_date(contributor.findtext("PersonDate[PersonDateRole='007']/Date"))
            author.birthday = birthdates.isodate
            author.birthyear = birthdates.year
            author.century_active = birthdates.century
            author.year_for_matching = birthdates.year_for_matching

            deathdays = convert_date(contributor.findtext("PersonDate[PersonDateRole='008']/Date"))
            author.deathday = deathdays.isodate
            author.deathyear = deathdays.year

            bio = contributor.findtext("BiographicalNote")
            morebio = contributor.findtext("ContributorDescription")
            affiliation = contributor.findtext("ProfessionalAffiliation/Affiliation")
            affiliation_position = contributor.findtext(
                "ProfessionalAffiliation/ProfessionalPosition"
            )
            website = contributor.findtext("Website/WebsiteLink")
            author.bio = "\n\n".join(
                x for x in (bio, morebio, affiliation, affiliation_position, website) if x
            )

            # todo this could be better, we don't have a multiple roles concept
            author.forced_role = ContributorRole.OTHER
            for e in contributor.findall("ContributorRole"):
                if e.text is None:
                    continue
                author.forced_role = contributor_code_to_role.get(e.text, ContributorRole.OTHER)

            author.identifiers = {}

            author.year_for_matching = None

            authors.append(author)

        return authors

    def get_work(self, product_xml: str) -> ProcessedWorkData | None:
        product = etree.fromstring(product_xml)
        work = ProcessedWorkData()

        title = product.findtext("Title/TitleText")
        if title is None:
            return None

        work.title = title

        work.description = product.findtext("OtherText/Text", default="")

        # series = product.findtext("Series/TitleOfSeries")
        # series_no = product.findtext("Series/NumberWithinSeries")
        # work.description += f"\n\nSeries: {series}, #{series_no}" if series else None

        thedate = convert_date(product.findtext("PublicationDate"))
        work.first_published_date = thedate.isodate
        work.first_published_year = thedate.year
        work.first_published_century = thedate.century
        work.year_for_matching = thedate.year_for_matching

        return work


def convert_date(datein: str | None) -> DateSeries:
    if datein is None:
        return DateSeries(
            isodate=None,
            year=None,
            century=None,
            year_for_matching=None,
        )

    # it's either YYYYMMDD, YYYYMM, or YYYY

    try:
        converteddate = date.strptime(datein, "%Y%m%d")
        return DateSeries(
            isodate=converteddate.isoformat(),
            year=converteddate.year,
            century=(converteddate.year // 100) + 1,
            year_for_matching=converteddate.year,
        )
    except ValueError:
        pass

    year = int(datein[0:4])
    if year:
        return DateSeries(
            isodate=None,
            year=year,
            century=(year // 100) + 1,
            year_for_matching=year,
        )

    return DateSeries(
        isodate=None,
        year=None,
        century=None,
        year_for_matching=None,
    )
