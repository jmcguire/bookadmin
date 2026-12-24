from django.db import models

from social.common import MessageState

from .abstract_models import TimeStampedFieldsMixin


class Conversation(models.Model):
    pass
    # an abstract place where a single conversation happens
    # it could be a post on a wall, on an authors page, wherever


class ConversationOnAuthor(models.Model):
    # an author can have one conversation on them
    conversation = models.OneToOneField("social.Conversation", on_delete=models.PROTECT)
    catalog_author = models.OneToOneField(
        "catalog.CatalogAuthor",
        on_delete=models.PROTECT,
        primary_key=True,
        related_name="conversation",
    )


class ConversationMessage(TimeStampedFieldsMixin):
    conversation = models.ForeignKey("social.Conversation", on_delete=models.PROTECT)
    user = models.ForeignKey("social.User", on_delete=models.PROTECT)
    text = models.CharField(max_length=1_000, null=True, blank=True)
    reply_to = models.ForeignKey(
        "social.ConversationMessage", on_delete=models.PROTECT, null=True, blank=True
    )
    review = models.ForeignKey(
        "social.UserShelfBookRead", on_delete=models.PROTECT, null=True, blank=True
    )
    # can have a review, or a text, but not both
    # also want a "user started" or "user finished" message?
    state = models.CharField(max_length=50, choices=MessageState)


class ConversationMessageMention(models.Model):
    # when a message tags a user, via a quote or a @username
    conversation_message = models.ForeignKey("social.ConversationMessage", on_delete=models.PROTECT)
    user = models.ForeignKey("social.User", on_delete=models.PROTECT)


class UserFollowingConversation(TimeStampedFieldsMixin):
    # state is set to YES by default, but if set to NO then it won't even be recommended
    conversation = models.ForeignKey("social.Conversation", on_delete=models.PROTECT)
    user = models.ForeignKey("social.User", on_delete=models.PROTECT)
    state = models.BooleanField()
