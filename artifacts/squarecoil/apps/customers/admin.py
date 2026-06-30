from django.contrib import admin
from .models import Customer, SiteInspection

class InspectionInline(admin.TabularInline):
    model = SiteInspection
    extra = 0

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['company_name', 'contact_person', 'phone', 'customer_type', 'permit_responsibility', 'created_at']
    list_filter = ['customer_type', 'permit_responsibility']
    search_fields = ['company_name', 'contact_person', 'email']
    inlines = [InspectionInline]

@admin.register(SiteInspection)
class SiteInspectionAdmin(admin.ModelAdmin):
    list_display = ['customer', 'inspection_date', 'inspector', 'installation_difficulty']
