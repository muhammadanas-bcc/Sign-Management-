from django import forms
from .models import Customer, SiteInspection


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['company_name', 'contact_person', 'email', 'phone', 'address',
                  'billing_address', 'shipping_address', 'customer_type', 'tax_id',
                  'notes', 'permit_responsibility', 'permit_type', 'permit_status',
                  'permit_cost', 'permit_state', 'permit_expiry']
        widgets = {
            'company_name': forms.TextInput(attrs={'class': 'form-control'}),
            'contact_person': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'billing_address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'shipping_address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'customer_type': forms.Select(attrs={'class': 'form-select'}),
            'tax_id': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'permit_responsibility': forms.Select(attrs={'class': 'form-select'}),
            'permit_type': forms.TextInput(attrs={'class': 'form-control'}),
            'permit_status': forms.TextInput(attrs={'class': 'form-control'}),
            'permit_cost': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'permit_state': forms.TextInput(attrs={'class': 'form-control'}),
            'permit_expiry': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }


class SiteInspectionForm(forms.ModelForm):
    class Meta:
        model = SiteInspection
        fields = ['inspection_date', 'inspector', 'width', 'height',
                  'installation_difficulty', 'electrical_required', 'notes', 'photos']
        widgets = {
            'inspection_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'inspector': forms.Select(attrs={'class': 'form-select'}),
            'width': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'height': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'installation_difficulty': forms.Select(attrs={'class': 'form-select'}),
            'electrical_required': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'photos': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from apps.accounts.models import User
        self.fields['inspector'].queryset = User.objects.filter(is_active=True)
