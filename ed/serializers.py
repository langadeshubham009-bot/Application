from rest_framework import serializers
from .models import EligibilityDetail


class EligibilityDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = EligibilityDetail
        fields = [
            "ed_trace_id",
            "case_num",
            "plan_name",
            "plan_status",
            "elig_start_date",
            "elig_end_date",
            "benefit_amt",
            "denial_reason",
            "created_date",
        ]
        read_only_fields = fields