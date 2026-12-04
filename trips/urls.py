from django.urls import path

from . import views

app_name = "trips"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("plans/", views.plan_list, name="plan_list"),
    path("plans/new/", views.plan_create, name="create"),
    path("plans/<int:pk>/edit/", views.plan_update, name="update"),
    path("plans/<int:pk>/delete/", views.plan_delete, name="delete"),
]
