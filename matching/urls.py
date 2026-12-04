from django.urls import path

from . import views

app_name = "matching"

urlpatterns = [
    path("", views.matching_list, name="list"),
    path("requests/", views.join_requests, name="requests"),
    path("requests/send/<int:plan_id>/", views.send_join_request, name="send_request"),
    path("requests/<int:request_id>/respond/", views.respond_join_request, name="respond_request"),
    path("reviews/<int:request_id>/", views.submit_review, name="submit_review"),
    path("notifications/", views.notifications, name="notifications"),
    path("notifications/mark-read/", views.mark_notifications_read, name="mark_notifications_read"),
]
