from django.db import models
from django.conf import settings


class Production(models.Model):
    STAGE_CHOICES = [
        ('DESIGN', 'Design'),
        ('MATERIAL_PREP', 'Material Preparation'),
        ('FABRICATION', 'Fabrication'),
        ('PAINTING', 'Painting/Finishing'),
        ('ELECTRICAL', 'Electrical'),
        ('ASSEMBLY', 'Assembly'),
        ('QUALITY_CHECK', 'Quality Check'),
        ('DONE', 'Done'),
    ]
    STATUS_CHOICES = [
        ('NOT_STARTED', 'Not Started'),
        ('IN_PROGRESS', 'In Progress'),
        ('PAUSED', 'Paused'),
        ('COMPLETED', 'Completed'),
        ('ISSUE', 'Issue Reported'),
    ]

    job = models.OneToOneField('jobs.Job', on_delete=models.CASCADE, related_name='production')
    current_stage = models.CharField(max_length=20, choices=STAGE_CHOICES, default='DESIGN')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='NOT_STARTED')
    assigned_employees = models.ManyToManyField(settings.AUTH_USER_MODEL, blank=True, related_name='productions')
    time_started = models.DateTimeField(null=True, blank=True)
    time_completed = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    issue_description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Production: {self.job}"


class ProductionLog(models.Model):
    production = models.ForeignKey(Production, on_delete=models.CASCADE, related_name='logs')
    stage = models.CharField(max_length=20)
    action = models.CharField(max_length=300)
    notes = models.TextField(blank=True)
    logged_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']


class ProductionPhoto(models.Model):
    production = models.ForeignKey(Production, on_delete=models.CASCADE, related_name='photos')
    photo = models.ImageField(upload_to='production_photos/')
    caption = models.CharField(max_length=200, blank=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)


class MaterialUsage(models.Model):
    production = models.ForeignKey(Production, on_delete=models.CASCADE, related_name='material_usages')
    material = models.ForeignKey('inventory.Inventory', on_delete=models.SET_NULL, null=True)
    quantity_used = models.DecimalField(max_digits=10, decimal_places=2)
    notes = models.CharField(max_length=200, blank=True)
    recorded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    recorded_at = models.DateTimeField(auto_now_add=True)
