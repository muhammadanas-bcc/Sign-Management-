from django.contrib import admin
from .models import Invoice, InvoiceItem, Payment

class ItemInline(admin.TabularInline):
    model = InvoiceItem
    extra = 0

class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0

@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'job', 'status', 'total_amount', 'amount_paid', 'balance_due', 'due_date']
    list_filter = ['status']
    inlines = [ItemInline, PaymentInline]

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['invoice', 'payment_date', 'amount', 'method', 'reference_number']
    list_filter = ['method']
