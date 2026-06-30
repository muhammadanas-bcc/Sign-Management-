from django.db import models
from django.conf import settings


class Installation(models.Model):
    STATUS_CHOICES = [
        ('SCHEDULED', 'Scheduled'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
        ('RESCHEDULED', 'Rescheduled'),
    ]

    job = models.OneToOneField('jobs.Job', on_delete=models.CASCADE, related_name='installation')
    installation_date = models.DateField()
    installation_team = models.ManyToManyField(settings.AUTH_USER_MODEL, blank=True, related_name='installations')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='SCHEDULED')
    address = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    customer_signature = models.ImageField(upload_to='signatures/', blank=True, null=True)
    completion_date = models.DateTimeField(null=True, blank=True)
    issues = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Installation: {self.job} on {self.installation_date}"


class InstallationPhoto(models.Model):
    installation = models.ForeignKey(Installation, on_delete=models.CASCADE, related_name='photos')
    photo = models.ImageField(upload_to='installation_photos/')
    caption = models.CharField(max_length=200, blank=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
