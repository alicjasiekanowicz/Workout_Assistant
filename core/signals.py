from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from core.models import UserProfile, UserPoints

@receiver(post_save, sender=User)
def create_user_related(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)
        UserPoints.objects.create(user=instance)