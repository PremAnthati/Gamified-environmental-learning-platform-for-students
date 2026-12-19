from django.http import JsonResponse
from django.views.csrf import csrf_failure


def csrf_error(request, reason=""):
    if request.path.startswith("/api/v1/"):
        return JsonResponse(
            {
                "error": {
                    "status": 403,
                    "details": {"detail": "CSRF validation failed."},
                }
            },
            status=403,
        )
    return csrf_failure(request, reason)
