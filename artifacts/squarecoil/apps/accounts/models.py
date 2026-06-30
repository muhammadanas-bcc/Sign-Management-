from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_CHOICES = [
        ('BOSS', 'Boss (Owner)'),
        ('PROJECT_MANAGER', 'Project Manager'),
        ('SALES', 'Sales Team'),
        ('PRODUCTION', 'Production Team'),
        ('INSTALLATION', 'Installation Team'),
        ('FINANCE', 'Finance Team'),
        ('ADMIN', 'System Administrator'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='SALES')
    phone = models.CharField(max_length=20, blank=True)
    department = models.CharField(max_length=100, blank=True)
    is_active = models.BooleanField(default=True)
    profile_photo = models.ImageField(upload_to='profiles/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    @property
    def is_boss(self):
        return self.role == 'BOSS'

    @property
    def is_project_manager(self):
        return self.role == 'PROJECT_MANAGER'

    @property
    def is_sales(self):
        return self.role == 'SALES'

    @property
    def is_production(self):
        return self.role == 'PRODUCTION'

    @property
    def is_installation(self):
        return self.role == 'INSTALLATION'

    @property
    def is_finance(self):
        return self.role == 'FINANCE'

    @property
    def can_manage_users(self):
        return self.role in ('BOSS', 'PROJECT_MANAGER', 'ADMIN')

    @property
    def can_view_finance(self):
        return self.role in ('BOSS', 'FINANCE', 'PROJECT_MANAGER')

    @property
    def can_manage_pricing(self):
        return self.role in ('BOSS', 'PROJECT_MANAGER')
