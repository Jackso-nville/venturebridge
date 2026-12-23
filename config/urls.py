from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from startups.views import home

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("startups/", include("startups.urls")),
    path("network/", include("connections.urls")),
    path("messages/", include("messaging.urls")),
    path("notifications/", include("notifications.urls")),
    path("opportunities/", include("opportunities.urls")),
    path("moderation/", include("moderation.urls")),
    path("", home, name="home"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
