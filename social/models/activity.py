from django.db import models

from .abstract_models import TimeStampedFieldsMixin


# a giant table that makes constructing global walls and user feed easier.
class Activity(TimeStampedFieldsMixin):
    user = models.ForeignKey("social.User", on_delete=models.PROTECT)

    user_post = models.ForeignKey(
        "social.UserPost", on_delete=models.PROTECT, null=True, blank=True
    )
    user_read = models.ForeignKey(
        "social.UserBookRead", on_delete=models.PROTECT, null=True, blank=True
    )
    user_shelved = models.ForeignKey(
        "social.UserShelfBook", on_delete=models.PROTECT, null=True, blank=True
    )
    conversation_message = models.ForeignKey(
        "social.ConversationMessage", on_delete=models.PROTECT, null=True, blank=True
    )
    user_followed_conversation = models.ForeignKey(
        "social.UserFollowingConversation", on_delete=models.PROTECT, null=True, blank=True
    )
    user_followed_author = models.ForeignKey(
        "social.UserFollowingAuthor", on_delete=models.PROTECT, null=True, blank=True
    )


# kinds of activity
# active - a user does something
# passive - e.g. an author birthday, a book published, an book reading anniversary
