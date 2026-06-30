from django import forms
from .models import Installation


class InstallationForm(forms.ModelForm):
    class Meta:
        model = Installation
        fields = ['job', 'installation_date', 'installation_team', 'status', 'address', 'notes', 'issues']
        widgets = {
            'job': forms.Select(attrs={'class': 'form-select'}),
            'installation_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'installation_team': forms.SelectMultiple(attrs={'class': 'form-select', 'size': '4'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'issues': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from apps.accounts.models import User
        from apps.jobs.models import Job
        self.fields['installation_team'].queryset = User.objects.filter(is_active=True, role__in=['INSTALLATION', 'PROJECT_MANAGER'])
        self.fields['job'].queryset = Job.objects.filter(status__in=['READY_INSTALL', 'QUALITY_CHECK'])
