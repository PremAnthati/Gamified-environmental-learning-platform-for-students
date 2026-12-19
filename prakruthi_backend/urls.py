from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView

from . import health

urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/live/", health.live, name="live"),
    path("health/ready/", health.ready, name="ready"),
]

if settings.ENABLE_LEGACY:
    urlpatterns += [path("api/", include("api.urls"))]
    urlpatterns += [
        path(route, TemplateView.as_view(template_name=template))
        for route, template in (
            ("", "index.html"),
            ("index.html", "index.html"),
            ("learn.html", "learn.html"),
            ("play.html", "play.html"),
            ("tasks.html", "tasks.html"),
            ("leaderboard.html", "leaderboard.html"),
        )
    ]
