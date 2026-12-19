from pathlib import Path

from django.conf import settings
from django.http import FileResponse, HttpResponse
from django.views.decorators.http import require_safe


@require_safe
def frontend(request):
    index = Path(settings.FRONTEND_DIST) / "index.html"
    if not index.is_file():
        return HttpResponse(
            "Build the React client before serving the application.", status=503
        )
    return FileResponse(
        index.open("rb"),
        content_type="text/html",
        headers={"Cache-Control": "no-cache"},
    )
