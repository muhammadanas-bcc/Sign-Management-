from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import SignType, SignCategory, DimensionPricing, PricingRule
from .forms import SignTypeForm, SignCategoryForm, DimensionPricingForm, PricingRuleForm


def can_manage(user):
    return user.role in ('BOSS', 'PROJECT_MANAGER')


@login_required
def pricing_dashboard(request):
    sign_types = SignType.objects.select_related('category').all()
    pricing_rules = PricingRule.objects.filter(is_active=True)
    return render(request, 'pricing/dashboard.html', {
        'sign_types': sign_types, 'pricing_rules': pricing_rules
    })


@login_required
def sign_type_list(request):
    sign_types = SignType.objects.select_related('category').all()
    return render(request, 'pricing/sign_type_list.html', {'sign_types': sign_types})


@login_required
def sign_type_create(request):
    if not can_manage(request.user):
        messages.error(request, 'Permission denied.')
        return redirect('pricing:dashboard')
    form = SignTypeForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Sign type created.')
        return redirect('pricing:sign_type_list')
    return render(request, 'pricing/sign_type_form.html', {'form': form, 'title': 'Add Sign Type'})


@login_required
def sign_type_update(request, pk):
    if not can_manage(request.user):
        messages.error(request, 'Permission denied.')
        return redirect('pricing:dashboard')
    sign_type = get_object_or_404(SignType, pk=pk)
    form = SignTypeForm(request.POST or None, instance=sign_type)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Sign type updated.')
        return redirect('pricing:sign_type_list')
    return render(request, 'pricing/sign_type_form.html', {'form': form, 'title': f'Edit: {sign_type.name}', 'object': sign_type})


@login_required
def pricing_rule_list(request):
    rules = PricingRule.objects.all()
    return render(request, 'pricing/rule_list.html', {'rules': rules})


@login_required
def pricing_rule_create(request):
    if not can_manage(request.user):
        messages.error(request, 'Permission denied.')
        return redirect('pricing:dashboard')
    form = PricingRuleForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Pricing rule created.')
        return redirect('pricing:rule_list')
    return render(request, 'pricing/rule_form.html', {'form': form, 'title': 'Add Pricing Rule'})


@login_required
def pricing_rule_update(request, pk):
    if not can_manage(request.user):
        messages.error(request, 'Permission denied.')
        return redirect('pricing:dashboard')
    rule = get_object_or_404(PricingRule, pk=pk)
    form = PricingRuleForm(request.POST or None, instance=rule)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Pricing rule updated.')
        return redirect('pricing:rule_list')
    return render(request, 'pricing/rule_form.html', {'form': form, 'title': f'Edit Rule: {rule.name}', 'object': rule})


@login_required
def get_sign_pricing(request):
    """AJAX endpoint to get pricing for a sign type based on dimensions."""
    sign_type_id = request.GET.get('sign_type_id')
    width = float(request.GET.get('width', 0))
    height = float(request.GET.get('height', 0))
    area = width * height

    try:
        sign_type = SignType.objects.get(pk=sign_type_id)
        material_cost = float(sign_type.base_material_cost)
        labor_cost = float(sign_type.base_labor_cost)
        installation_cost = float(sign_type.base_installation_cost)

        for dp in sign_type.dimension_pricing.all():
            if dp.dimension_type == 'WIDTH':
                if float(dp.min_value) <= width and (dp.max_value is None or width <= float(dp.max_value)):
                    material_cost += width * float(dp.price_per_unit)
            elif dp.dimension_type == 'HEIGHT':
                if float(dp.min_value) <= height and (dp.max_value is None or height <= float(dp.max_value)):
                    material_cost += height * float(dp.price_per_unit)
            elif dp.dimension_type == 'AREA':
                if float(dp.min_value) <= area and (dp.max_value is None or area <= float(dp.max_value)):
                    material_cost += area * float(dp.price_per_unit)

        tax_rule = PricingRule.objects.filter(rule_type='TAX', is_active=True).first()
        tax_rate = float(tax_rule.value) if tax_rule else 0

        subtotal = material_cost + labor_cost + installation_cost
        tax_amount = subtotal * tax_rate / 100
        total = subtotal + tax_amount

        return JsonResponse({
            'material_cost': round(material_cost, 2),
            'labor_cost': round(labor_cost, 2),
            'installation_cost': round(installation_cost, 2),
            'tax_rate': tax_rate,
            'tax_amount': round(tax_amount, 2),
            'total': round(total, 2),
        })
    except SignType.DoesNotExist:
        return JsonResponse({'error': 'Sign type not found'}, status=404)
