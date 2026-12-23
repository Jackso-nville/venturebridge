from django.urls import path
from . import views

urlpatterns = [
    path("", views.conversations, name="conversations"),
    path("<str:username>/", views.thread, name="thread"),
    path("<str:username>/poll/", views.poll, name="message_poll"),
]
