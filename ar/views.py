import logging

from rest_framework import viewsets, mixins, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Application
from .serializers import ApplicationRegistrationSerializer, ApplicationSerializer
from .services import ApplicationRegistrationService

logger = logging.getLogger("ies")


class ApplicationRegistrationAPIView(APIView):
    """
    POST /api/ar/register/
    Case Worker registers a new citizen application.
    Maps to your Java AR API.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):
        logger.info("AR registration request received from user=%s", request.user.user_email)

        serializer = ApplicationRegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        application = ApplicationRegistrationService.register(
            serializer.validated_data, created_by_user=request.user
        )

        response_data = ApplicationSerializer(application).data
        return Response(
            {"success": True, "message": "Application registered successfully.", "data": response_data},
            status=status.HTTP_201_CREATED,
        )


class ApplicationViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    """
    GET /api/ar/applications/           -> list
    GET /api/ar/applications/{case_num}/ -> retrieve

    Read-only on purpose: applications are only ever created through the
    registration workflow above (which enforces SSA-WEB verification) —
    never via a generic create/update/delete endpoint.
    """

    queryset = Application.objects.all().order_by("-created_date")
    serializer_class = ApplicationSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = "case_num"

