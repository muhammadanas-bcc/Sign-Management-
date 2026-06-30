from django.db import models
from django.conf import settings


class Customer(models.Model):
    CUSTOMER_TYPE_CHOICES = [
        ('BUSINESS', 'Business'),
        ('INDIVIDUAL', 'Individual'),
        ('GOVERNMENT', 'Government'),
        ('NON_PROFIT', 'Non-Profit'),
    ]
    PERMIT_CHOICES = [
        ('COMPANY', 'Company Applies'),
        ('CUSTOMER', 'Customer Applies'),
        ('NOT_REQUIRED', 'Not Required'),
    ]

    company_name = models.CharField(max_length=200)
    contact_person = models.CharField(max_length=200)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20)
    address = models.TextField()
    billing_address = models.TextField(blank=True)
    shipping_address = models.TextField(blank=True)
    customer_type = models.CharField(max_length=20, choices=CUSTOMER_TYPE_CHOICES, default='BUSINESS')
    tax_id = models.CharField(max_length=50, blank=True)
    notes = models.TextField(blank=True)
    permit_responsibility = models.CharField(max_length=20, choices=PERMIT_CHOICES, default='COMPANY')
    permit_type = models.CharField(max_length=200, blank=True)
    permit_status = models.CharField(max_length=100, blank=True)
    permit_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    permit_state = models.CharField(max_length=50, blank=True)
    permit_expiry = models.DateField(null=True, blank=True)
    lead = models.OneToOneField('leads.Lead', on_delete=models.SET_NULL, null=True, blank=True, related_name='customer')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.company_name} ({self.contact_person})"


class SiteInspection(models.Model):
    DIFFICULTY_CHOICES = [
        ('EASY', 'Easy'), ('MEDIUM', 'Medium'), ('HARD', 'Hard'), ('COMPLEX', 'Complex')
    ]
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='inspections')
    inspection_date = models.DateField()
    inspector = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    width = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    height = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    installation_difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES, default='MEDIUM')
    electrical_required = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    photos = models.ImageField(upload_to='inspections/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Inspection for {self.customer} on {self.inspection_date}"
