from django.contrib import admin
from .models import Notice


@admin.register(Notice)
class NoticeAdmin(admin.ModelAdmin):
    list_display = ("notice_id", "case_num", "ed_trace", "notice_status", "print_date", "created_date")
    list_filter = ("notice_status",)