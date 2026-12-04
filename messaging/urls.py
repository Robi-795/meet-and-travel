from django.urls import path

from . import views

app_name = "messaging"

urlpatterns = [
    path("", views.inbox, name="inbox"),
    path("chat/<int:request_id>/", views.chat_room, name="chat"),
    path("chat/<int:request_id>/messages/", views.message_feed, name="feed"),
    path("chat/<int:request_id>/send/", views.send_message, name="send"),
]
