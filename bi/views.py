from django.shortcuts import render

# Create your views here.
import logging

from rest_framework import mixins, viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import BenefitInfo
from .serializers import BenefitInfoSerializer
from .services import BIBatchService, current_month_year
from accounts.permissions import IsAdmin

logger = logging.getLogger("ies")


class BenefitInfoViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    """
    GET /api/bi/benefits/               -> list (filter by ?case_num=&benefit_month_year=)
    GET /api/bi/benefits/{benefit_id}/  -> retrieve

    Read-only — benefit records are only ever created by the batch process.
    """

    serializer_class = BenefitInfoSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = "benefit_id"

    def get_queryset(self):
        qs = BenefitInfo.objects.all().order_by("-benefit_month_year")
        case_num = self.request.query_params.get("case_num")
        month_year = self.request.query_params.get("benefit_month_year")
        if case_num:
            qs = qs.filter(case_num=case_num)
        if month_year:
            qs = qs.filter(benefit_month_year=month_year)
        return qs


class RunBIBatchAPIView(APIView):
    """
    POST /api/bi/batch/run/  — Admin only.
    Manually triggers the monthly benefit payment batch (normally runs
    on a monthly schedule via the `run_bi_batch` management command).
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):
        month_year = request.query_params.get("month_year")
        logger.info("BI batch manually triggered by user=%s month_year=%s", request.user.user_email, month_year)
        summary = BIBatchService.run_batch(month_year=month_year)
        return Response(summary, status=status.HTTP_200_OK)


class BIBatchStatusAPIView(APIView):
    """GET /api/bi/batch/status/ — how many approved cases are waiting to be paid this month."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        month_year = request.query_params.get("month_year") or current_month_year()
        return Response(
            {"month_year": month_year, "pending_cases": BIBatchService.pending_count(month_year)}
        )
