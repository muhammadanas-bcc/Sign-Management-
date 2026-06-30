from django.db import models
from django.conf import settings


class Lead(models.Model):
    STATUS_CHOICES = [
        ('NEW', 'New'),
        ('CONTACTED', 'Contacted'),
        ('QUALIFIED', 'Qualified'),
        ('ESTIMATE_SENT', 'Estimate Sent'),
        ('WON', 'Won'),
        ('LOST', 'Lost'),
        ('NO_RESPONSE', 'No Response'),
        ('ON_HOLD', 'On Hold'),
    ]
    SOURCE_CHOICES = [
        ('WEBSITE', 'Website'),
        ('WALK_IN', 'Walk-In'),
        ('PHONE', 'Phone Call'),
        ('FACEBOOK', 'Facebook'),
        ('INSTAGRAM', 'Instagram'),
        ('GOOGLE', 'Google'),
        ('REFERRAL', 'Referral'),
        ('EMAIL', 'Email'),
        ('OTHER', 'Other'),
    ]

    company_name = models.CharField(max_length=200)
    contact_person = models.CharField(max_length=200)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20)
    address = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='NEW')
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default='OTHER')
    sign_type = models.CharField(max_length=200, blank=True)
    notes = models.TextField(blank=True)
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='assigned_leads'
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name='created_leads'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    next_follow_up = models.DateField(null=True, blank=True)
    converted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.company_name} - {self.contact_person}"


class LeadFollowUp(models.Model):
    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name='follow_ups')
    contacted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    method = models.CharField(max_length=50, choices=[
        ('PHONE', 'Phone'), ('EMAIL', 'Email'), ('IN_PERSON', 'In Person'), ('OTHER', 'Other')
    ], default='PHONE')
    notes = models.TextField()
    next_follow_up = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Follow-up for {self.lead} on {self.created_at.date()}"


class LeadDocument(models.Model):
    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name='documents')
    file = models.FileField(upload_to='lead_docs/')
    name = models.CharField(max_length=200)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
