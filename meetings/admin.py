from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Meeting

@admin.register(Meeting)
class MeetingAdmin(admin.ModelAdmin):
    list_display = ("id", "client_name", "meeting_date", "start_time", "user", "status", "approval_status", "expenses")
    list_filter = ("status", "approval_status", "meeting_date", "user")
    search_fields = ("client_name", "contact_person", "user__username", "email", "contact_number")
    readonly_fields = ("duration_minutes", "created_at", "updated_at")