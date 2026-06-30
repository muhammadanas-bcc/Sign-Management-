from django.db import models


class SignCategory(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class SignType(models.Model):
    category = models.ForeignKey(SignCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='sign_types')
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    base_material_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    base_labor_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    base_installation_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class DimensionPricing(models.Model):
    DIMENSION_TYPE = [
        ('WIDTH', 'Per Width Unit'),
        ('HEIGHT', 'Per Height Unit'),
        ('AREA', 'Per Square Unit'),
    ]
    sign_type = models.ForeignKey(SignType, on_delete=models.CASCADE, related_name='dimension_pricing')
    dimension_type = models.CharField(max_length=10, choices=DIMENSION_TYPE, default='AREA')
    min_value = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    max_value = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    price_per_unit = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return f"{self.sign_type} - {self.get_dimension_type_display()}: ${self.price_per_unit}/unit"


class PricingRule(models.Model):
    RULE_TYPE = [
        ('TAX', 'Tax Percentage'),
        ('PRIORITY', 'Priority Charge'),
        ('INSTALLATION', 'Installation Cost'),
        ('LABOR', 'Labor Rate'),
        ('PERMIT_STATE', 'Permit Cost by State'),
    ]
    rule_type = models.CharField(max_length=20, choices=RULE_TYPE)
    name = models.CharField(max_length=200)
    value = models.DecimalField(max_digits=10, decimal_places=4)
    state = models.CharField(max_length=50, blank=True, help_text='For permit state rules')
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.get_rule_type_display()}: {self.name} = {self.value}"
