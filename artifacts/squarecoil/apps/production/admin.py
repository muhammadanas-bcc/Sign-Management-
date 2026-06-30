from django.contrib import admin
from .models import Production, ProductionLog, ProductionPhoto, MaterialUsage

class LogInline(admin.TabularInline):
    model = ProductionLog
    extra = 0
    readonly_fields = ['created_at']

@admin.register(Production)
class ProductionAdmin(admin.ModelAdmin):
    list_display = ['job', 'current_stage', 'status', 'time_started', 'time_completed']
    list_filter = ['status', 'current_stage']
    filter_horizontal = ['assigned_employees']
    inlines = [LogInline]
