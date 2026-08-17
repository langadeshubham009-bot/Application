import logging

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import EligibilityDetailSerializer
from .services import EligibilityDeterminationService

logger = logging.getLogger("ies")


class DetermineEligibilityAPIView(APIView):
    """
    POST /api/ed/applications/{case_num}/determine/?force=true
    Runs eligibility rules for every plan the citizen selected in DC.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request, case_num):
        force = request.query_params.get("force", "false").lower() == "true"
        logger.info("ED determine requested by user=%s case_num=%s force=%s",
                    request.user.user_email, case_num, force)

        results = EligibilityDeterminationService.determine(case_num, force=force)
        return Response(
            {
                "case_num": case_num,
                "results": EligibilityDetailSerializer(results, many=True).data,
            },
            status=status.HTTP_201_CREATED,
        )


class EligibilityResultsAPIView(APIView):
    """GET /api/ed/applications/{case_num}/results/"""

    permission_classes = [IsAuthenticated]

    def get(self, request, case_num):
        results = EligibilityDeterminationService.get_results(case_num)
        return Response(EligibilityDetailSerializer(results, many=True).data)