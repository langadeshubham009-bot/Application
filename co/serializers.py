from rest_framework import serializers
from .models import Notice


class NoticeSerializer(serializers.ModelSerializer):
    plan_name = serializers.CharField(source="ed_trace.plan_name", read_only=True)
    plan_status = serializers.CharField(source="ed_trace.plan_status", read_only=True)

    class Meta:
        model = Notice
        fields = [
            "notice_id",
            "case_num",
            "ed_trace",
            "plan_name",
            "plan_status",
            "co_pdf_url",
            "print_date",
            "notice_status",
            "created_date",
        ]
        read_only_fields = fields