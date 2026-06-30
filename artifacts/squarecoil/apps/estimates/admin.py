from django.contrib import admin
from .models import Estimate, EstimateItem

class ItemInline(admin.TabularInline):
    model = EstimateItem
    extra = 0

@admin.register(Estimate)
class EstimateAdmin(admin.ModelAdmin):
    list_display = ['estimate_number', 'customer', 'status', 'total_amount', 'created_at']
    list_filter = ['status', 'priority']
    search_fields = ['estimate_number', 'customer__company_name']
    inlines = [ItemInline]
