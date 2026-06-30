from django.contrib import admin
from .models import SignCategory, SignType, DimensionPricing, PricingRule

class DimensionInline(admin.TabularInline):
    model = DimensionPricing
    extra = 1

@admin.register(SignCategory)
class SignCategoryAdmin(admin.ModelAdmin):
    list_display = ['name']

@admin.register(SignType)
class SignTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'base_material_cost', 'base_labor_cost', 'is_active']
    list_filter = ['category', 'is_active']
    inlines = [DimensionInline]

@admin.register(PricingRule)
class PricingRuleAdmin(admin.ModelAdmin):
    list_display = ['name', 'rule_type', 'value', 'state', 'is_active']
    list_filter = ['rule_type', 'is_active']
