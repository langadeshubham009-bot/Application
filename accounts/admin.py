from django.contrib import admin
from .models import User, Plan


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("user_id", "full_name", "user_email", "role_id", "acc_status", "active_sw")
    list_filter = ("role_id", "acc_status", "active_sw")
    search_fields = ("full_name", "user_email", "user_ssn")


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ("plan_id", "plan_name", "plan_category", "plan_start_date", "plan_end_date", "active_sw")
    list_filter = ("plan_name", "active_sw")