from django.contrib import admin
from .models import Lead, LeadFollowUp, LeadDocument

class FollowUpInline(admin.TabularInline):
    model = LeadFollowUp
    extra = 0

@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ['company_name', 'contact_person', 'status', 'source', 'assigned_to', 'created_at']
    list_filter = ['status', 'source']
    search_fields = ['company_name', 'contact_person', 'email']
    inlines = [FollowUpInline]

@admin.register(LeadFollowUp)
class LeadFollowUpAdmin(admin.ModelAdmin):
    list_display = ['lead', 'contacted_by', 'method', 'created_at']
