from datetime import date

from rest_framework import serializers
from .models import Income, Education, Child, PlanSelection
from accounts.models import Plan


class IncomeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Income
        fields = ["income_id", "salary_income", "rent_income", "property_income", "case_num"]
        read_only_fields = ["income_id", "case_num"]

    def validate_salary_income(self, value):
        if value < 0:
            raise serializers.ValidationError("salary_income cannot be negative.")
        return value

    def validate_rent_income(self, value):
        if value < 0:
            raise serializers.ValidationError("rent_income cannot be negative.")
        return value

    def validate_property_income(self, value):
        if value < 0:
            raise serializers.ValidationError("property_income cannot be negative.")
        return value


class EducationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Education
        fields = ["education_id", "highest_degree", "graduation_year", "university", "case_num"]
        read_only_fields = ["education_id", "case_num"]

    def validate_graduation_year(self, value):
        if value and (value < 1950 or value > date.today().year):
            raise serializers.ValidationError("graduation_year looks invalid.")
        return value


class ChildSerializer(serializers.ModelSerializer):
    class Meta:
        model = Child
        fields = ["child_id", "child_name", "child_dob", "child_ssn", "case_num"]
        read_only_fields = ["child_id", "case_num"]

    def validate_child_dob(self, value):
        if value > date.today():
            raise serializers.ValidationError("child_dob cannot be in the future.")
        return value


class PlanSelectionSerializer(serializers.Serializer):
    """
    Plain serializer — accepts a list of plan_ids to select for a case.
    Not a ModelSerializer because it writes multiple PlanSelection rows
    at once, which is workflow logic, not a single object save.
    """

    plan_ids = serializers.ListField(
        child=serializers.IntegerField(), allow_empty=False, min_length=1
    )

    def validate_plan_ids(self, value):
        existing_ids = set(Plan.objects.filter(plan_id__in=value, active_sw="Y").values_list("plan_id", flat=True))
        missing = set(value) - existing_ids
        if missing:
            raise serializers.ValidationError(f"Unknown or inactive plan_id(s): {sorted(missing)}")
        return value


class PlanSelectionReadSerializer(serializers.ModelSerializer):
    plan_name = serializers.CharField(source="plan.plan_name", read_only=True)

    class Meta:
        model = PlanSelection
        fields = ["plan_selection_id", "plan", "plan_name"]


class DCSummarySerializer(serializers.Serializer):
    """
    Read-only combined snapshot of everything collected for a case —
    used by GET /api/dc/applications/{case_num}/summary/
    """

    case_num = serializers.IntegerField()
    income = IncomeSerializer(allow_null=True)
    education = EducationSerializer(allow_null=True)
    children = ChildSerializer(many=True)
    selected_plans = PlanSelectionReadSerializer(many=True)