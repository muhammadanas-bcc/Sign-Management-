from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Customer, SiteInspection
from .forms import CustomerForm, SiteInspectionForm


@login_required
def customer_list(request):
    customers = Customer.objects.select_related('created_by').all()
    search = request.GET.get('q', '')
    if search:
        customers = customers.filter(company_name__icontains=search) | customers.filter(contact_person__icontains=search)
    return render(request, 'customers/list.html', {'customers': customers, 'search': search})


@login_required
def customer_detail(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    inspections = customer.inspections.select_related('inspector').all()
    jobs = customer.jobs.all() if hasattr(customer, 'jobs') else []
    return render(request, 'customers/detail.html', {
        'customer': customer, 'inspections': inspections, 'jobs': jobs
    })


@login_required
def customer_create(request):
    form = CustomerForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        customer = form.save(commit=False)
        customer.created_by = request.user
        customer.save()
        messages.success(request, f'Customer "{customer.company_name}" created successfully.')
        return redirect('customers:detail', pk=customer.pk)
    return render(request, 'customers/form.html', {'form': form, 'title': 'Add New Customer'})


@login_required
def customer_update(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    form = CustomerForm(request.POST or None, instance=customer)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Customer updated successfully.')
        return redirect('customers:detail', pk=customer.pk)
    return render(request, 'customers/form.html', {'form': form, 'title': f'Edit: {customer.company_name}', 'customer': customer})


@login_required
def inspection_create(request, customer_pk):
    customer = get_object_or_404(Customer, pk=customer_pk)
    form = SiteInspectionForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        inspection = form.save(commit=False)
        inspection.customer = customer
        inspection.save()
        messages.success(request, 'Site inspection added.')
        return redirect('customers:detail', pk=customer.pk)
    return render(request, 'customers/inspection_form.html', {'form': form, 'customer': customer})
