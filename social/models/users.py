from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q

from social.common import BookFormat, BookGottenFrom, BookReadingStatus

from .abstract_models import TimeStampedFieldsMixin


class User(TimeStampedFieldsMixin):
    handle = models.CharField(max_length=200)
    email = models.CharField(max_length=200)
    about = models.CharField(max_length=200, null=True, blank=True)


class UserBook(TimeStampedFieldsMixin):
    user = models.ForeignKey("social.User", on_delete=models.PROTECT)
    catalog_work = models.ForeignKey("catalog.CatalogWork", on_delete=models.PROTECT)
    catalog_edition = models.ForeignKey(
        "catalog.CatalogEdition", on_delete=models.PROTECT, null=True, blank=True
    )
    owned = models.BooleanField(null=True, blank=True)
    # todo: could own one book in multiple formats
    format = models.CharField(max_length=50, choices=BookFormat, null=True, blank=True)
    where = models.CharField(max_length=50, choices=BookGottenFrom, null=True, blank=True)
    rating = models.SmallIntegerField(
        null=True, blank=True, validators=[MinValueValidator(0), MaxValueValidator(3)]
    )


class UserBookActivity(TimeStampedFieldsMixin):
    # there should only be one "in progress" activity on a book
    # once it's "finished" the record is deleted and moved to a UserBookFinished
    user_book = models.OneToOneField("social.UserBook", on_delete=models.PROTECT)
    catalog_edition = models.ForeignKey(
        "catalog.CatalogEdition", on_delete=models.PROTECT, null=True, blank=True
    )
    status = models.CharField(max_length=50, choices=BookReadingStatus)

    # cover (is this implied by the edition?)
    started_on_date = models.DateTimeField(null=True, blank=True)

    # for tracking reading progress
    current_page = models.SmallIntegerField(null=True, blank=True)
    total_pages = models.SmallIntegerField(null=True, blank=True)
    percentage = models.SmallIntegerField(null=True, blank=True)


class UserBookFinished(TimeStampedFieldsMixin):
    # can be multiple "finishes" on a book
    user_book = models.ForeignKey("social.UserBook", on_delete=models.PROTECT)
    catalog_edition = models.ForeignKey(
        "catalog.CatalogEdition", on_delete=models.PROTECT, null=True, blank=True
    )

    started_on_date = models.DateTimeField(null=True, blank=True)
    finished_on_date = models.DateTimeField(null=True, blank=True)
    finished_on_year = models.SmallIntegerField(null=True, blank=True)

    review = models.CharField(max_length=200, null=True, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(rating__null=True) | Q(rating__gte=0) & Q(rating__lte=3),
                name="rating_between_0_and_3",
            )
        ]


class UserShelfBookRecommendedBy(TimeStampedFieldsMixin):
    # a book can be recommended by multiple sources
    user_shelf_book = models.ForeignKey("social.UserShelfBook", on_delete=models.PROTECT)
    recommended_by = models.ForeignKey("social.RecommendedBy", on_delete=models.PROTECT)


class UserToReadAuthor(TimeStampedFieldsMixin):
    # for if you have an author on your toread pile, but you don't care what book
    user = models.ForeignKey("social.User", on_delete=models.PROTECT)
    catalog_author = models.ForeignKey("catalog.CatalogAuthor", on_delete=models.PROTECT)
    recommended_by = models.ForeignKey(
        "social.RecommendedBy", on_delete=models.PROTECT, null=True, blank=True
    )


class RecommendedBy(models.Model):
    # we try to keep track of where a recommendation came from
    # and, if it's a user, notify them
    by_user = models.ForeignKey("social.User", on_delete=models.PROTECT, null=True, blank=True)
    by_message = models.ForeignKey(
        "social.ConversationMessage", on_delete=models.PROTECT, null=True, blank=True
    )
    by_url = models.CharField(max_length=200, null=True, blank=True)
    note = models.CharField(max_length=200, null=True, blank=True)
    notified_on = models.DateTimeField(null=True, blank=True)  # when the recommender was notified


class UserFollowingUser(TimeStampedFieldsMixin):
    # a mutual following is a friendship
    followee = models.ForeignKey("social.User", on_delete=models.PROTECT, related_name="followers")
    follower = models.ForeignKey("social.User", on_delete=models.PROTECT, related_name="following")


class UserFollowingAuthor(TimeStampedFieldsMixin):
    user = models.ForeignKey("social.User", on_delete=models.PROTECT)
    catalog_author = models.ForeignKey("catalog.CatalogAuthor", on_delete=models.PROTECT)


class UserPost(TimeStampedFieldsMixin):
    user = models.ForeignKey("social.User", on_delete=models.PROTECT)
    text = models.CharField(max_length=1000)
    conversation = models.ForeignKey("social.Conversation", on_delete=models.PROTECT)
