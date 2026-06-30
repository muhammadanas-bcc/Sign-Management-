from django.db import models
from django.conf import settings
from django.utils import timezone


class Job(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('MATERIAL_ORDERED', 'Material Ordered'),
        ('PRODUCTION', 'In Production'),
        ('QUALITY_CHECK', 'Quality Check'),
        ('READY_INSTALL', 'Ready for Installation'),
        ('INSTALLED', 'Installed'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]
    PRIORITY_CHOICES = [
        ('NORMAL', 'Normal'),
        ('RUSH', 'Rush (+15%)'),
        ('URGENT', 'Urgent (+25%)'),
    ]
    PERMIT_CHOICES = [
        ('NOT_REQUIRED', 'Not Required'),
        ('COMPANY', 'Company Applies'),
        ('CUSTOMER', 'Customer Applies'),
        ('APPLIED', 'Applied'),
        ('APPROVED', 'Permit Approved'),
    ]

    job_number = models.CharField(max_length=50, unique=True)
    customer = models.ForeignKey('customers.Customer', on_delete=models.CASCADE, related_name='jobs')
    estimate = models.OneToOneField('estimates.Estimate', on_delete=models.SET_NULL, null=True, blank=True, related_name='job')
    title = models.CharField(max_length=300)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='NORMAL')
    permit_status = models.CharField(max_length=20, choices=PERMIT_CHOICES, default='NOT_REQUIRED')
    deadline = models.DateField(null=True, blank=True)
    expected_completion = models.DateField(null=True, blank=True)
    actual_completion = models.DateField(null=True, blank=True)
    progress_percentage = models.IntegerField(default=0)
    assigned_to = models.ManyToManyField(settings.AUTH_USER_MODEL, blank=True, related_name='assigned_jobs')
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='created_jobs')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"JOB-{self.job_number}: {self.title}"

    @property
    def days_remaining(self):
        if self.deadline:
            delta = self.deadline - timezone.now().date()
            return delta.days
        return None

    @property
    def is_delayed(self):
        if self.deadline and self.status not in ('COMPLETED', 'CANCELLED'):
            return timezone.now().date() > self.deadline
        return False

    @property
    def total_days(self):
        if self.actual_completion:
            return (self.actual_completion - self.created_at.date()).days
        return (timezone.now().date() - self.created_at.date()).days
