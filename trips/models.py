from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse

TRIP_TYPE_CHOICES = [
    ("budget", "Budget"),
    ("luxury", "Luxury"),
    ("solo", "Solo"),
    ("group", "Group"),
]


class TravelPlan(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="travel_plans")
    destination = models.CharField(max_length=140)
    budget = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    start_date = models.DateField()
    end_date = models.DateField()
    trip_type = models.CharField(max_length=20, choices=TRIP_TYPE_CHOICES)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["start_date", "destination"]

    def __str__(self):
        return f"{self.destination} ({self.start_date:%b %d, %Y})"

    def clean(self):
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError({"end_date": "End date must be on or after the start date."})

    def get_absolute_url(self):
        return reverse("trips:update", kwargs={"pk": self.pk})
