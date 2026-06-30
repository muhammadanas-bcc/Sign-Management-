from django import forms
from .models import SignType, SignCategory, DimensionPricing, PricingRule


class SignCategoryForm(forms.ModelForm):
    class Meta:
        model = SignCategory
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }


class SignTypeForm(forms.ModelForm):
    class Meta:
        model = SignType
        fields = ['category', 'name', 'description', 'base_material_cost', 'base_labor_cost', 'base_installation_cost', 'is_active']
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'base_material_cost': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'base_labor_cost': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'base_installation_cost': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class DimensionPricingForm(forms.ModelForm):
    class Meta:
        model = DimensionPricing
        fields = ['sign_type', 'dimension_type', 'min_value', 'max_value', 'price_per_unit']
        widgets = {
            'sign_type': forms.Select(attrs={'class': 'form-select'}),
            'dimension_type': forms.Select(attrs={'class': 'form-select'}),
            'min_value': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'max_value': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'price_per_unit': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }


class PricingRuleForm(forms.ModelForm):
    class Meta:
        model = PricingRule
        fields = ['rule_type', 'name', 'value', 'state', 'is_active']
        widgets = {
            'rule_type': forms.Select(attrs={'class': 'form-select'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'value': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.0001'}),
            'state': forms.TextInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
