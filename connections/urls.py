from django.urls import path
from . import views

urlpatterns = [
    path("", views.inbox, name="inbox"),
    path("request/<str:username>/", views.send_request, name="send_request"),
    path("<int:pk>/respond/", views.respond, name="respond_request"),
]
