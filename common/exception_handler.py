"""
Centralized exception handler for the whole IES API.

This is the DRF equivalent of your Java AppExceptionHandler.java —
one place that catches every exception thrown anywhere in a view/service
and converts it into a consistent JSON error shape, while also logging it.

Wired in via settings.py:
    REST_FRAMEWORK = {
        "EXCEPTION_HANDLER": "common.exception_handler.custom_exception_handler",
        ...
    }
"""

import logging

from django.core.exceptions import ObjectDoesNotExist
from django.db import DatabaseError
from rest_framework.views import exception_handler as drf_default_exception_handler
from rest_framework.response import Response
from rest_framework import status

logger = logging.getLogger("ies")


def custom_exception_handler(exc, context):
    """
    context contains: {"view": <the view instance>, "request": <the request>, "args": ..., "kwargs": ...}
    """

    view = context.get("view")
    request = context.get("request")
    view_name = view.__class__.__name__ if view else "UnknownView"

    # 1) Let DRF handle anything it already knows how to translate
    #    (its own APIException subclasses, validation errors, auth errors, etc.)
    response = drf_default_exception_handler(exc, context)

    if response is not None:
        # DRF successfully mapped it (e.g. our custom APIException subclasses,
        # ValidationError, AuthenticationFailed, PermissionDenied, NotFound...)
        logger.warning(
            "Handled exception in %s: %s | status=%s | detail=%s",
            view_name, exc.__class__.__name__, response.status_code, response.data,
        )
        # Normalize the response shape so every error looks the same to the frontend
        response.data = {
            "success": False,
            "error_code": getattr(exc, "default_code", "error"),
            "message": response.data.get("detail", response.data) if isinstance(response.data, dict) else response.data,
        }
        return response

    # 2) Handle Django-specific exceptions DRF doesn't know about by default
    if isinstance(exc, ObjectDoesNotExist):
        logger.warning("Object not found in %s: %s", view_name, str(exc))
        return Response(
            {"success": False, "error_code": "not_found", "message": "Requested object was not found."},
            status=status.HTTP_404_NOT_FOUND,
        )

    if isinstance(exc, DatabaseError):
        # Never leak raw DB error text (table/column names, SQL) to the client
        logger.error("Database error in %s: %s", view_name, str(exc), exc_info=True)
        return Response(
            {"success": False, "error_code": "database_error", "message": "A database error occurred."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    # 3) Anything else is a genuine unexpected bug — log full traceback,
    #    never expose the raw exception message to the client.
    logger.error(
        "Unhandled exception in %s: %s", view_name, str(exc), exc_info=True,
        extra={"request_path": getattr(request, "path", "unknown")},
    )
    return Response(
        {
            "success": False,
            "error_code": "internal_error",
            "message": "An unexpected error occurred. Please contact support.",
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )

