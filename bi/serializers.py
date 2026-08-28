from rest_framework import serializers
from .models import BenefitInfo


class BenefitInfoSerializer(serializers.ModelSerializer):
    citizen_name = serializers.CharField(source="case_num.name", read_only=True)

    class Meta:
        model = BenefitInfo
        fields = [
            "benefit_id",
            "case_num",
            "citizen_name",
            "benefit_month_year",
            "benefit_amt",
            "transaction_date",
            "transaction_status",
        ]
        read_only_fields = fields
