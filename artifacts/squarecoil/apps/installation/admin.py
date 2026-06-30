from django.contrib import admin
from .models import Installation, InstallationPhoto

class PhotoInline(admin.TabularInline):
    model = InstallationPhoto
    extra = 0

@admin.register(Installation)
class InstallationAdmin(admin.ModelAdmin):
    list_display = ['job', 'installation_date', 'status', 'completion_date']
    list_filter = ['status']
    filter_horizontal = ['installation_team']
    inlines = [PhotoInline]
