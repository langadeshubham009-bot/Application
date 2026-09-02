"""
Health check endpoint. Used by:
- Docker's own HEALTHCHECK instruction
- The ALB target group's health check
- ECS, to decide if a task is healthy enough to receive traffic

Deliberately checks a real DB connection, not just "process is up" —
a container that's running but can't reach MySQL is NOT healthy,
and the ALB should stop sending it traffic.
"""

import logging

from django.db import connection
from django.http import JsonResponse

logger = logging.getLogger(__name__)


def health_check(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")

        return JsonResponse({"status": "healthy"}, status=200)

    except Exception as e:
        logger.exception("Health check database connection failed")

        return JsonResponse(
            {"status": "unhealthy", "error": str(e)},
            status=503
        )