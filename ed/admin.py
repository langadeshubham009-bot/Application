from django.contrib import admin
from .models import EligibilityDetail


@admin.register(EligibilityDetail)
class EligibilityDetailAdmin(admin.ModelAdmin):
    list_display = ("ed_trace_id", "case_num", "plan_name", "plan_status", "benefit_amt", "created_date")
    list_filter = ("plan_name", "plan_status")