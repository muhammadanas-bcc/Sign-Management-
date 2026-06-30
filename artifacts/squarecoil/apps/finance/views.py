from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
import uuid
from datetime import date
from .models import Invoice, Payment
from .forms import InvoiceForm, PaymentForm


def generate_invoice_number():
    return f"{date.today().strftime('%Y%m')}-{str(uuid.uuid4())[:6].upper()}"


@login_required
def invoice_list(request):
    invoices = Invoice.objects.select_related('job', 'job__customer', 'created_by').all()
    status_filter = request.GET.get('status', '')
    if status_filter:
        invoices = invoices.filter(status=status_filter)
    totals = Invoice.objects.aggregate(
        total_revenue=Sum('total_amount'),
        total_paid=Sum('amount_paid'),
        total_outstanding=Sum('balance_due'),
    )
    return render(request, 'finance/invoice_list.html', {
        'invoices': invoices,
        'status_choices': Invoice.STATUS_CHOICES,
        'status_filter': status_filter,
        'totals': totals,
    })


@login_required
def invoice_detail(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    items = invoice.items.all()
    payments = invoice.payments.select_related('recorded_by').all()
    payment_form = PaymentForm()
    if request.method == 'POST' and 'add_payment' in request.POST:
        payment_form = PaymentForm(request.POST)
        if payment_form.is_valid():
            payment = payment_form.save(commit=False)
            payment.invoice = invoice
            payment.recorded_by = request.user
            payment.save()
            invoice.update_balance()
            messages.success(request, f'Payment of ${payment.amount} recorded.')
            return redirect('finance:invoice_detail', pk=pk)
    return render(request, 'finance/invoice_detail.html', {
        'invoice': invoice, 'items': items, 'payments': payments, 'payment_form': payment_form
    })


@login_required
def invoice_create(request):
    form = InvoiceForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        invoice = form.save(commit=False)
        invoice.invoice_number = generate_invoice_number()
        invoice.balance_due = invoice.total_amount
        invoice.created_by = request.user
        invoice.save()
        messages.success(request, f'Invoice {invoice.invoice_number} created.')
        return redirect('finance:invoice_detail', pk=invoice.pk)
    return render(request, 'finance/invoice_form.html', {'form': form, 'title': 'Create Invoice'})


@login_required
def invoice_update(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    form = InvoiceForm(request.POST or None, instance=invoice)
    if request.method == 'POST' and form.is_valid():
        form.save()
        invoice.update_balance()
        messages.success(request, 'Invoice updated.')
        return redirect('finance:invoice_detail', pk=invoice.pk)
    return render(request, 'finance/invoice_form.html', {'form': form, 'title': f'Edit Invoice {invoice.invoice_number}', 'invoice': invoice})


@login_required
def payment_list(request):
    payments = Payment.objects.select_related('invoice', 'invoice__job', 'invoice__job__customer', 'recorded_by').all()
    return render(request, 'finance/payment_list.html', {'payments': payments})
