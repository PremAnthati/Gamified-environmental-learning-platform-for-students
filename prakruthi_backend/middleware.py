from django.http import JsonResponse


class ApiUploadLimit:
    limit = 3 * 1024 * 1024 + 64 * 1024

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.method == "POST" and request.path.startswith("/api/v1/challenges/"):
            content_length = request.META.get("CONTENT_LENGTH") or "0"
            if content_length.isdecimal() and int(content_length) > self.limit:
                return JsonResponse(
                    {
                        "error": {
                            "status": 413,
                            "details": {
                                "evidence": "Upload a JPEG or PNG under 3 MB.",
                            },
                        }
                    },
                    status=413,
                )
        return self.get_response(request)
