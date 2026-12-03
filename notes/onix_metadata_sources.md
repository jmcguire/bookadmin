# Bulk ONIX metadata sources

For a book database, the priority is actual bulk bibliographic records rather than sample XML files or individual ISBN lookups.

## 1. Publicly downloadable ONIX dumps

| Source | Contents | Download |
|---|---|---|
| Directory of Open Access Books (DOAB) | Multilingual academic books across numerous publishers | [ONIX 3.0 XML](https://memo.doabooks.org/file/oapen/DOAB_ONIX.xml) |
| OAPEN | Open-access academic books and chapters | [Metadata downloads](https://oapen.org/librarians/metadata) |
| Vernon Press | Academic publisher catalogue; 27 MB XML | [ONIX 3.1 download](https://vernonpress.com/downloads) |
| John Benjamins | Academic books, particularly linguistics and humanities | [ONIX 3.0 collections](https://benjamins.com/catalog/collections) |
| Open Book Publishers | Independent academic publisher catalogue | [Metadata downloads](https://www.openbookpublishers.com/libraries/marc-records) |
| Cambridge University Press (2018) | Archived publisher and distributor metadata; 65.9 MB compressed | [Internet Archive](https://archive.org/download/onix-for-books) |

DOAB and OAPEN are particularly attractive because their metadata is explicitly made available for reuse by libraries and aggregators. There will be substantial overlap between them.

## 2. Large publisher catalogues

These are potentially more valuable because they include commercially published books, not just open-access academic publications.

### [Wiley — Full metadata downloads](https://catalogimages.wiley.com/)

Wiley maintains a public download portal with full monthly catalogues and incremental weekly updates. ONIX 2.1; regular updates; multiple regional catalogues.

| Example available Wiley files | Size |
|---|---:|
| Print books – Australia global | 234 MB |
| Global license catalogue | 110 MB |
| O-Books monthly full | 87 MB |

File sizes advertised by Wiley, not uncompressed sizes or record counts.

### [Cambridge University Press — DataShop](https://datashop.cambridge.org/)

Free registration. Select titles by publication date, subject, availability and region. Supports one-off downloads and recurring FTP delivery, with over 70 available metadata fields.

### [De Gruyter Brill — Metadata portal](https://www.degruyterbrill.com/publishing/metadata)

Offers ONIX metadata and FTP distribution. Current ONIX feed access may require contacting its metadata team.

### [Oxford University Press — ONIX feeds](https://help.oup.com.au/hc/en-us/articles/360001202695-How-do-I-access-your-Onix-feeds)

Complete weekly ONIX 3.0 catalogues and daily incremental updates. Requires requesting access to the download URLs. This is the Australian/New Zealand operation.

### [University of California Press](https://www.ucpress.edu/resources/booksellers)

Approximately 4,000 backlist titles in print. Offers weekly ONIX updates and custom metadata files upon request.

## 3. Open metadata aggregators

**[Thoth Open Metadata](https://thoth.pub/publishers)** is another particularly interesting discovery.

- More than 90 participating publishers.
- Full publisher-level catalogue exports.
- ONIX 2.1, 3.0 and 3.1 support.
- REST export API and GraphQL API.
- All metadata released under CC0, with unrestricted reuse.

This makes Thoth particularly suitable for a commercial Goodreads alternative, without introducing metadata licensing problems.

## 4. Commercial book industry feeds

These are worth investigating, although access may require registration, approval or payment.

| Provider | Coverage | Access |
|---|---|---|
| [Bowker](https://bowkerbookdata.proquest.com/data-feeds) | Global print books, ebooks and audiobooks | Commercial |
| [TitlePage](https://titlepage.zendesk.com/hc/en-au/articles/58168919619097-TitlePage-Downloads-Page) | Australian publishing and distribution industry | Publisher-level ONIX dumps |
| [Llewellyn](https://ww.llewellynencyclopedia.com/booksellers/onix.php) | Spirituality, occult, mythology and related books | FTP feeds |
| [Penguin Random House](https://www.penguinrandomhouse.com/) | Large general-interest and fiction catalogue | Commercial distribution feeds |

Unrestricted public download access was not established for these sources.

## 5. General-interest books and fiction

Most of the public datasets are heavily academic. These additional sources may help address that imbalance.

- **[NewSouth Books](https://newsouthbooks.com.au/resources/)** — offers a complete ONIX catalogue export, plus monthly releases covering fiction, nonfiction, children's books and academic titles.
- **[Ingram ONIX Premium](https://ingramdataservices.zendesk.com/hc/en-us/articles/8376871492749-ONIX-Premium-Package)** — extensive commercial bibliographic database, including series, contributors and edition information.
- **[BookNet Canada BiblioShare](https://booknetcanada.ca/bibliographic-data-distribution/)** — full ONIX records for the Canadian market, although accessed through individual title requests rather than bulk dumps.

## Recommended import priority

| Priority | Source |
|---:|---|
| 1 | Wiley |
| 2 | Cambridge DataShop |
| 3 | DOAB |
| 4 | NewSouth Books |
| 5 | Thoth |
| 6 | OAPEN |
| 7 | De Gruyter Brill |
| 8 | Vernon Press |
| 9 | John Benjamins |

**Important caveat:** publicly downloadable metadata is not necessarily openly licensed metadata. DOAB and Thoth explicitly provide CC0 licensing. For commercial publishers, verify redistribution rights before incorporating descriptions and other copyrighted material into your public website.

The original research reported verifying advertised feed availability, but did not download and parse each archive to determine actual product counts, metadata completeness or ISBN overlap. This Markdown copy preserves the original research claims and links without independently re-verifying them; chat-specific citation markers and graphics have been replaced by ordinary Markdown links and tables.
