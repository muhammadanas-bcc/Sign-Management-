from django.contrib import admin
from .models import Job

@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ['job_number', 'title', 'customer', 'status', 'priority', 'deadline', 'progress_percentage']
    list_filter = ['status', 'priority', 'permit_status']
    search_fields = ['job_number', 'title', 'customer__company_name']
    filter_horizontal = ['assigned_to']
