from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import User
from candidates.models import Candidates


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):

    if created:

        if instance.role == User.CANDIDATE:
            Candidates.objects.create(
                user=instance
            )