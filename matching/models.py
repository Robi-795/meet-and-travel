from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from trips.models import TravelPlan

REQUEST_STATUS_CHOICES = [
    ("pending", "Pending"),
    ("accepted", "Accepted"),
    ("rejected", "Rejected"),
]


class JoinRequest(models.Model):
    travel_plan = models.ForeignKey(
        TravelPlan,
        on_delete=models.CASCADE,
        related_name="join_requests",
    )
    requester = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="sent_join_requests",
    )
    status = models.CharField(
        max_length=20,
        choices=REQUEST_STATUS_CHOICES,
        default="pending",
    )
    note = models.TextField(blank=True)
    owner_seen = models.BooleanField(default=False)
    requester_seen = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["travel_plan", "requester"],
                name="unique_join_request_per_trip_requester",
            )
        ]

    def __str__(self):
        return f"{self.requester} -> {self.travel_plan} ({self.status})"

    @property
    def owner(self):
        return self.travel_plan.user

    def clean(self):
        if self.travel_plan_id and self.requester_id == self.travel_plan.user_id:
            raise ValidationError("You cannot request to join your own trip.")

    def can_chat(self):
        return self.status == "accepted"


class Review(models.Model):
    reviewer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="written_reviews",
    )
    reviewed_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="received_reviews",
    )
    travel_plan = models.ForeignKey(
        TravelPlan,
        on_delete=models.CASCADE,
        related_name="reviews",
    )
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["reviewer", "reviewed_user", "travel_plan"],
                name="unique_review_for_user_trip",
            )
        ]

    def __str__(self):
        return f"{self.rating}/5 for {self.reviewed_user} by {self.reviewer}"

    def clean(self):
        if self.reviewer_id == self.reviewed_user_id:
            raise ValidationError("You cannot review yourself.")
