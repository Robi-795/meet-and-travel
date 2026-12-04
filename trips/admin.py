from django.contrib import admin

from .models import TravelPlan


@admin.register(TravelPlan)
class TravelPlanAdmin(admin.ModelAdmin):
    list_display = ("destination", "user", "trip_type", "budget", "start_date", "end_date")
    list_filter = ("trip_type", "start_date")
    search_fields = ("destination", "user__username", "description")
