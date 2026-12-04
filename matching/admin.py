from django.contrib import admin

from .models import JoinRequest, Review


@admin.register(JoinRequest)
class JoinRequestAdmin(admin.ModelAdmin):
    list_display = ("travel_plan", "requester", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("travel_plan__destination", "requester__username")


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("reviewer", "reviewed_user", "travel_plan", "rating", "created_at")
    list_filter = ("rating", "created_at")
    search_fields = ("reviewer__username", "reviewed_user__username", "travel_plan__destination")
