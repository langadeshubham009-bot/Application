"""
Health check endpoint. Used by:
- Docker's own HEALTHCHECK instruction
- The ALB target group's health check
- ECS, to decide if a task is healthy enough to receive traffic

Deliberately checks a real DB connection, not just "process is up" —
a container that's running but can't reach MySQL is NOT healthy,
and the ALB should stop sending it traffic.
"""

from django.db import connection
from django.http import JsonResponse


def health_check(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        return JsonResponse({"status": "healthy"}, status=200)
    except Exception as e:
        return JsonResponse({"status": "unhealthy", "error": str(e)}, status=503)