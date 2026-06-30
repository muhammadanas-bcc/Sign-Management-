import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import date
from .models import Lead, LeadFollowUp
from .forms import LeadForm, LeadFollowUpForm
from apps.customers.models import Customer


@login_required
def lead_list(request):
    leads = Lead.objects.select_related('assigned_to', 'created_by').all()
    status_filter = request.GET.get('status', '')
    search = request.GET.get('q', '')
    if status_filter:
        leads = leads.filter(status=status_filter)
    if search:
        leads = leads.filter(company_name__icontains=search) | leads.filter(contact_person__icontains=search)
    counts = {s[0]: Lead.objects.filter(status=s[0]).count() for s in Lead.STATUS_CHOICES}
    # Build list of (status, label, count) tuples for easy template iteration
    status_counts = [(s[0], s[1], counts.get(s[0], 0)) for s in Lead.STATUS_CHOICES]
    context = {
        'leads': leads,
        'status_choices': Lead.STATUS_CHOICES,
        'status_counts': status_counts,
        'status_filter': status_filter,
        'search': search,
        'today': date.today(),
        'lead_counts_json': json.dumps(counts),
    }
    return render(request, 'leads/list.html', context)


@login_required
def lead_detail(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    follow_ups = lead.follow_ups.select_related('contacted_by').all()
    follow_up_form = LeadFollowUpForm()
    if request.method == 'POST' and 'add_followup' in request.POST:
        follow_up_form = LeadFollowUpForm(request.POST)
        if follow_up_form.is_valid():
            fu = follow_up_form.save(commit=False)
            fu.lead = lead
            fu.contacted_by = request.user
            fu.save()
            if fu.next_follow_up:
                lead.next_follow_up = fu.next_follow_up
                lead.save()
            messages.success(request, 'Follow-up added.')
            return redirect('leads:detail', pk=pk)
    return render(request, 'leads/detail.html', {'lead': lead, 'follow_ups': follow_ups, 'follow_up_form': follow_up_form})


@login_required
def lead_create(request):
    form = LeadForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        lead = form.save(commit=False)
        lead.created_by = request.user
        lead.save()
        messages.success(request, f'Lead "{lead.company_name}" created successfully.')
        return redirect('leads:detail', pk=lead.pk)
    return render(request, 'leads/form.html', {'form': form, 'title': 'Add New Lead'})


@login_required
def lead_update(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    form = LeadForm(request.POST or None, instance=lead)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Lead updated successfully.')
        return redirect('leads:detail', pk=lead.pk)
    return render(request, 'leads/form.html', {'form': form, 'title': f'Edit Lead: {lead.company_name}', 'lead': lead})


@login_required
def lead_delete(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    if request.method == 'POST':
        lead.delete()
        messages.success(request, 'Lead deleted.')
        return redirect('leads:list')
    return render(request, 'leads/confirm_delete.html', {'lead': lead})


@login_required
def lead_convert(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    if lead.status == 'WON':
        messages.warning(request, 'Lead already converted.')
        return redirect('leads:detail', pk=pk)
    if Customer.objects.filter(email=lead.email, company_name=lead.company_name).exists():
        messages.warning(request, 'A customer with this info already exists.')
        return redirect('leads:detail', pk=pk)
    customer = Customer.objects.create(
        company_name=lead.company_name,
        contact_person=lead.contact_person,
        email=lead.email,
        phone=lead.phone,
        address=lead.address,
        lead=lead,
        created_by=request.user,
    )
    lead.status = 'WON'
    lead.converted_at = timezone.now()
    lead.save()
    messages.success(request, f'Lead converted to customer: {customer.company_name}')
    return redirect('customers:detail', pk=customer.pk)
