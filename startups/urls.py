from django.urls import path
from . import views

urlpatterns = [
    path("", views.startup_list, name="startup_list"),
    path("new/", views.startup_create, name="startup_create"),
    path("<int:pk>/", views.startup_detail, name="startup_detail"),
    path("<int:pk>/edit/", views.startup_edit, name="startup_edit"),
    path("<int:pk>/delete/", views.startup_delete, name="startup_delete"),
]
