from django import forms
from .models import Estimate, EstimateItem


class EstimateForm(forms.ModelForm):
    class Meta:
        model = Estimate
        fields = ['customer', 'status', 'notes', 'terms', 'permit_included', 'permit_cost',
                  'priority', 'priority_charge', 'tax_rate', 'valid_until']
        widgets = {
            'customer': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'terms': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'permit_included': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'permit_cost': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'priority': forms.Select(attrs={'class': 'form-select'}),
            'priority_charge': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'tax_rate': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'valid_until': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from apps.customers.models import Customer
        self.fields['customer'].queryset = Customer.objects.all().order_by('company_name')


class EstimateItemForm(forms.ModelForm):
    class Meta:
        model = EstimateItem
        fields = ['sign_type', 'description', 'width', 'height', 'quantity',
                  'material_cost', 'labor_cost', 'installation_cost']
        widgets = {
            'sign_type': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.TextInput(attrs={'class': 'form-control'}),
            'width': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'height': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'material_cost': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'labor_cost': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'installation_cost': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from apps.pricing.models import SignType
        self.fields['sign_type'].queryset = SignType.objects.filter(is_active=True)
        self.fields['sign_type'].required = False


EstimateItemFormSet = forms.inlineformset_factory(
    Estimate, EstimateItem, form=EstimateItemForm,
    extra=1, can_delete=True, min_num=1, validate_min=False
)
