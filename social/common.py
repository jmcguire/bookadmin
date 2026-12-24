from django.db import models


class MessageState(models.TextChoices):
    POSTED = "posted", "Posted"
    DELETED = "deleted", "Deleted"
    HIDDEN = "hidden", "Hidden"


class BookGottenFrom(models.TextChoices):
    # this is a fuzzy idea, need to hone in on what it actually means
    BORROWED = "borrowed", "Borrowed"
    OWNED = "owned", "Owned"
    LIBRARY = "library", "Library"
    LITTLEFREELIBRARY = "littlefreelibrary", "Little Free Library"
    FOUND = "found", "Found"
    STOLEN = "stolen", "Stolen"
    LIBBY = "stolen", "Stolen"
    ANNIESARCHIVE = "anniesarchive", "Annie's Archive"


class BookFormat(models.TextChoices):
    PHYSICAL = "physical", "Physical"
    EBOOK = "ebook", "Ebook"


class BookReadingStatus(models.TextChoices):
    READ = "read", "Read"
    TOREAD = "toread", "To Read"
    READING = "reading", "Reading"
    PAUSED = "paused", "Paused"
    ABANDONED = "abandoned", "Abandoned"
