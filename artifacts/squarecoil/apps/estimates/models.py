from django.db import models
from django.conf import settings


class Estimate(models.Model):
    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('SENT', 'Sent to Customer'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
        ('REVISED', 'Revised'),
    ]

    estimate_number = models.CharField(max_length=50, unique=True)
    customer = models.ForeignKey('customers.Customer', on_delete=models.CASCADE, related_name='estimates')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='DRAFT')
    notes = models.TextField(blank=True)
    terms = models.TextField(blank=True)
    permit_included = models.BooleanField(default=False)
    permit_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    priority = models.CharField(max_length=20, choices=[
        ('NORMAL', 'Normal'), ('RUSH', 'Rush'), ('URGENT', 'Urgent')
    ], default='NORMAL')
    priority_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    valid_until = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"EST-{self.estimate_number} for {self.customer}"

    def calculate_totals(self):
        subtotal = sum(item.line_total for item in self.items.all())
        subtotal += self.permit_cost + self.priority_charge
        tax = subtotal * self.tax_rate / 100
        self.subtotal = subtotal
        self.tax_amount = tax
        self.total_amount = subtotal + tax
        self.save(update_fields=['subtotal', 'tax_amount', 'total_amount'])


class EstimateItem(models.Model):
    estimate = models.ForeignKey(Estimate, on_delete=models.CASCADE, related_name='items')
    sign_type = models.ForeignKey('pricing.SignType', on_delete=models.SET_NULL, null=True, blank=True)
    description = models.CharField(max_length=300)
    width = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    height = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    quantity = models.IntegerField(default=1)
    material_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    labor_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    installation_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    line_total = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    def save(self, *args, **kwargs):
        self.line_total = (self.material_cost + self.labor_cost + self.installation_cost) * self.quantity
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.description} ({self.estimate})"
