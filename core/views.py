from django.http import JsonResponse


def health_check(request):
    """Lightweight health check endpoint for monitoring and smoke tests."""
    return JsonResponse({"status": "ok"})
