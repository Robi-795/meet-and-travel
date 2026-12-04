from django.contrib.auth.models import User
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver

PREFERENCE_CHOICES = [
    ("budget", "Budget"),
    ("luxury", "Luxury"),
    ("solo", "Solo"),
    ("group", "Group"),
]

INTEREST_CHOICES = [
    ("adventure", "Adventure"),
    ("culture", "Culture"),
    ("food", "Food"),
    ("nature", "Nature"),
    ("photography", "Photography"),
    ("wellness", "Wellness"),
    ("history", "History"),
    ("nightlife", "Nightlife"),
]


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    name = models.CharField(max_length=120)
    profile_picture = models.ImageField(
        upload_to="profiles/",
        blank=True,
        null=True,
    )
    bio = models.TextField(blank=True)
    travel_preferences = models.JSONField(default=list, blank=True)
    interests = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name or self.user.username


@receiver(post_save, sender=User)
def create_or_update_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(
            user=instance,
            name=instance.get_full_name() or instance.username,
        )
    else:
        Profile.objects.get_or_create(
            user=instance,
            defaults={"name": instance.get_full_name() or instance.username},
        )
