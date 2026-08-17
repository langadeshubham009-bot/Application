import logging

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import (
    IncomeSerializer,
    EducationSerializer,
    ChildSerializer,
    PlanSelectionSerializer,
    PlanSelectionReadSerializer,
    DCSummarySerializer,
)
from .services import DataCollectionService

logger = logging.getLogger("ies")


class IncomeAPIView(APIView):
    """POST/GET /api/dc/applications/{case_num}/income/"""

    permission_classes = [IsAuthenticated]

    def post(self, request, case_num):
        serializer = IncomeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        income = DataCollectionService.save_income(case_num, serializer.validated_data)
        return Response(IncomeSerializer(income).data, status=status.HTTP_201_CREATED)

    def get(self, request, case_num):
        from .services import get_application_or_raise
        from .models import Income

        get_application_or_raise(case_num)
        income = Income.objects.filter(case_num=case_num).first()
        if income is None:
            return Response({"success": False, "message": "No income record yet."}, status=404)
        return Response(IncomeSerializer(income).data)


class EducationAPIView(APIView):
    """POST/GET /api/dc/applications/{case_num}/education/"""

    permission_classes = [IsAuthenticated]

    def post(self, request, case_num):
        serializer = EducationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        education = DataCollectionService.save_education(case_num, serializer.validated_data)
        return Response(EducationSerializer(education).data, status=status.HTTP_201_CREATED)

    def get(self, request, case_num):
        from .services import get_application_or_raise
        from .models import Education

        get_application_or_raise(case_num)
        education = Education.objects.filter(case_num=case_num).first()
        if education is None:
            return Response({"success": False, "message": "No education record yet."}, status=404)
        return Response(EducationSerializer(education).data)


class ChildrenAPIView(APIView):
    """POST/GET /api/dc/applications/{case_num}/children/"""

    permission_classes = [IsAuthenticated]

    def post(self, request, case_num):
        serializer = ChildSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        child = DataCollectionService.add_child(case_num, serializer.validated_data)
        return Response(ChildSerializer(child).data, status=status.HTTP_201_CREATED)

    def get(self, request, case_num):
        children = DataCollectionService.list_children(case_num)
        return Response(ChildSerializer(children, many=True).data)


class ChildDetailAPIView(APIView):
    """DELETE /api/dc/children/{child_id}/"""

    permission_classes = [IsAuthenticated]

    def delete(self, request, child_id):
        DataCollectionService.remove_child(child_id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class PlanSelectionAPIView(APIView):
    """POST /api/dc/applications/{case_num}/plan-selection/"""

    permission_classes = [IsAuthenticated]

    def post(self, request, case_num):
        serializer = PlanSelectionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        selections = DataCollectionService.select_plans(case_num, serializer.validated_data["plan_ids"])
        return Response(PlanSelectionReadSerializer(selections, many=True).data, status=status.HTTP_201_CREATED)


class DCSummaryAPIView(APIView):
    """GET /api/dc/applications/{case_num}/summary/"""

    permission_classes = [IsAuthenticated]

    def get(self, request, case_num):
        summary = DataCollectionService.get_summary(case_num)
        return Response(DCSummarySerializer(summary).data)