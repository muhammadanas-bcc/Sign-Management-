from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
import uuid
from .models import Estimate, EstimateItem
from .forms import EstimateForm, EstimateItemFormSet


def generate_estimate_number():
    from datetime import date
    return f"{date.today().strftime('%Y%m')}-{str(uuid.uuid4())[:6].upper()}"


@login_required
def estimate_list(request):
    estimates = Estimate.objects.select_related('customer', 'created_by').all()
    status_filter = request.GET.get('status', '')
    if status_filter:
        estimates = estimates.filter(status=status_filter)
    return render(request, 'estimates/list.html', {
        'estimates': estimates,
        'status_choices': Estimate.STATUS_CHOICES,
        'status_filter': status_filter,
    })


@login_required
def estimate_detail(request, pk):
    estimate = get_object_or_404(Estimate, pk=pk)
    items = estimate.items.select_related('sign_type').all()
    return render(request, 'estimates/detail.html', {'estimate': estimate, 'items': items})


@login_required
def estimate_create(request):
    form = EstimateForm(request.POST or None)
    if request.method == 'POST':
        formset = EstimateItemFormSet(request.POST, prefix='items')
        if form.is_valid() and formset.is_valid():
            estimate = form.save(commit=False)
            estimate.estimate_number = generate_estimate_number()
            estimate.created_by = request.user
            estimate.save()
            formset.instance = estimate
            formset.save()
            estimate.calculate_totals()
            messages.success(request, f'Estimate {estimate.estimate_number} created.')
            return redirect('estimates:detail', pk=estimate.pk)
    else:
        formset = EstimateItemFormSet(prefix='items')
        from apps.pricing.models import PricingRule
        tax_rule = PricingRule.objects.filter(rule_type='TAX', is_active=True).first()
        if tax_rule and not form.instance.pk:
            form.initial['tax_rate'] = tax_rule.value
    return render(request, 'estimates/form.html', {
        'form': form, 'formset': formset, 'title': 'Create Estimate'
    })


@login_required
def estimate_update(request, pk):
    estimate = get_object_or_404(Estimate, pk=pk)
    form = EstimateForm(request.POST or None, instance=estimate)
    if request.method == 'POST':
        formset = EstimateItemFormSet(request.POST, instance=estimate, prefix='items')
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            estimate.calculate_totals()
            messages.success(request, 'Estimate updated.')
            return redirect('estimates:detail', pk=estimate.pk)
    else:
        formset = EstimateItemFormSet(instance=estimate, prefix='items')
    return render(request, 'estimates/form.html', {
        'form': form, 'formset': formset, 'title': f'Edit Estimate {estimate.estimate_number}', 'estimate': estimate
    })


@login_required
def estimate_approve(request, pk):
    estimate = get_object_or_404(Estimate, pk=pk)
    estimate.status = 'APPROVED'
    estimate.save()
    messages.success(request, 'Estimate approved.')
    return redirect('estimates:detail', pk=pk)


@login_required
def estimate_to_job(request, pk):
    estimate = get_object_or_404(Estimate, pk=pk)
    if estimate.status != 'APPROVED':
        messages.error(request, 'Only approved estimates can be converted to jobs.')
        return redirect('estimates:detail', pk=pk)
    return redirect(f"/jobs/create/?estimate={pk}")
