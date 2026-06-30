from django import forms
from .models import Lead, LeadFollowUp


class LeadForm(forms.ModelForm):
    class Meta:
        model = Lead
        fields = ['company_name', 'contact_person', 'email', 'phone', 'address',
                  'status', 'source', 'sign_type', 'notes', 'assigned_to', 'next_follow_up']
        widgets = {
            'company_name': forms.TextInput(attrs={'class': 'form-control'}),
            'contact_person': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'source': forms.Select(attrs={'class': 'form-select'}),
            'sign_type': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'assigned_to': forms.Select(attrs={'class': 'form-select'}),
            'next_follow_up': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from apps.accounts.models import User
        self.fields['assigned_to'].queryset = User.objects.filter(is_active=True, role__in=['SALES', 'PROJECT_MANAGER', 'BOSS'])
        self.fields['assigned_to'].required = False


class LeadFollowUpForm(forms.ModelForm):
    class Meta:
        model = LeadFollowUp
        fields = ['method', 'notes', 'next_follow_up']
        widgets = {
            'method': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'next_follow_up': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }
