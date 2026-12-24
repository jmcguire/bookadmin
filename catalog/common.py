from django.db import models


class ContributorRole(models.TextChoices):
    ADAPTOR = "adaptor", "Adaptor"
    AFTERWORD = "afterwared", "Afterward"
    ARTIST = "artist", "Artist"
    AUTHOR = "author", "Author"
    COMMENTARY = "commentary", "Commentary"
    COVER = "cover", "Cover or Jacket"
    EDITOR = "editor", "Editor"
    EPIGRAPH = "epigraph", "Epigraph"
    EPILOGUE = "epilogue", "Epilogue"
    FOREWARD = "foreward", "Foreward"
    GRAPHIC = "graphic", "Graphic Artist or Designer"
    ILLUSTRATOR = "illustrator", "Illustrator"
    INTRODUCTION = "introduction", "Introduction"
    NARRATOR = "narrator", "Narrator"
    OTHER = "other", "Other"
    PHOTOGRAPHER = "photographer", "Photographer"
    PREFACE = "preface", "Preface"
    PROLOGUE = "prologue", "Prologue"
    TRANSLATOR = "translator", "Translator"
