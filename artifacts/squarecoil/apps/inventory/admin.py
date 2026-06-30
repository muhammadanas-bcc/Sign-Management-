from django.contrib import admin
from .models import Inventory, Supplier, MaterialCategory, StockTransaction

@admin.register(MaterialCategory)
class MaterialCategoryAdmin(admin.ModelAdmin):
    list_display = ['name']

@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ['name', 'contact_person', 'phone', 'email']

@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'current_stock', 'minimum_stock', 'unit', 'purchase_cost', 'is_low_stock']
    list_filter = ['category', 'unit']
    search_fields = ['name', 'sku']

@admin.register(StockTransaction)
class StockTransactionAdmin(admin.ModelAdmin):
    list_display = ['inventory', 'transaction_type', 'quantity', 'performed_by', 'created_at']
    list_filter = ['transaction_type']
