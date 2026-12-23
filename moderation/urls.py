from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("report/startup/<int:pk>/", views.report_startup, name="report_startup"),
    path("report/opportunity/<int:pk>/", views.report_opportunity, name="report_opportunity"),
    path("reports/<int:pk>/action/", views.report_action, name="report_action"),
]
