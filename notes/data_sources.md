# data sources

bulk data download options:

 - open library - main source, contributor-run
 - wikidata - CC0, https://www.wikidata.org/wiki/Special:EntityData/Q892.json
 - viaf - ODC-BY
 - library of congress name authority, https://id.loc.gov/authorities/names/n79005673.json
 - bookbrainz - CC0 and CC BY-SA, https://api.bookbrainz.org/1/author/4e8f8704-7c34-4a00-8ce5-f02bf26ca7df
 - marc - lots of structured fields, used by open library
 - open book genome project - no listed license, things like: readability scores, genres, moods, etc

queryable, no bulk download:

 - librevox - audiorecordings of public domain books, https://librivox.org/api/feed/authors/?id=1536&format=json

not appropriate for this project:

 - goodreads - no api keys, no licensing
 - librarything - no building competing datasets
 - storygraph - no api
 - isbdb - restrictive license, requires active subscription
 - google - cannot build databases, only live integration and caching
