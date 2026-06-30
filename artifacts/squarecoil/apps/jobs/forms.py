from django import forms
from .models import Job


class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = ['customer', 'estimate', 'title', 'status', 'priority', 'permit_status',
                  'deadline', 'expected_completion', 'progress_percentage', 'assigned_to', 'notes']
        widgets = {
            'customer': forms.Select(attrs={'class': 'form-select'}),
            'estimate': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'priority': forms.Select(attrs={'class': 'form-select'}),
            'permit_status': forms.Select(attrs={'class': 'form-select'}),
            'deadline': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'expected_completion': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'progress_percentage': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'max': '100'}),
            'assigned_to': forms.SelectMultiple(attrs={'class': 'form-select', 'size': '5'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from apps.accounts.models import User
        from apps.estimates.models import Estimate
        from apps.customers.models import Customer
        self.fields['assigned_to'].queryset = User.objects.filter(is_active=True)
        self.fields['estimate'].queryset = Estimate.objects.filter(status='APPROVED')
        self.fields['estimate'].required = False
        self.fields['customer'].queryset = Customer.objects.all().order_by('company_name')
