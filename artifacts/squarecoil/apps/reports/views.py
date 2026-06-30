from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Q
from datetime import date, timedelta


@login_required
def reports_index(request):
    from apps.leads.models import Lead
    from apps.customers.models import Customer
    from apps.jobs.models import Job
    from apps.finance.models import Invoice, Payment
    from apps.inventory.models import Inventory

    today = date.today()
    month_start = today.replace(day=1)
    year_start = today.replace(month=1, day=1)

    context = {
        'leads_total': Lead.objects.count(),
        'leads_won': Lead.objects.filter(status='WON').count(),
        'leads_lost': Lead.objects.filter(status='LOST').count(),
        'leads_this_month': Lead.objects.filter(created_at__gte=month_start).count(),
        'customers_total': Customer.objects.count(),
        'jobs_total': Job.objects.count(),
        'jobs_in_progress': Job.objects.filter(status='PRODUCTION').count(),
        'jobs_completed': Job.objects.filter(status='COMPLETED').count(),
        'jobs_pending': Job.objects.filter(status='PENDING').count(),
        'jobs_delayed': [j for j in Job.objects.filter(status__in=['PENDING', 'APPROVED', 'MATERIAL_ORDERED', 'PRODUCTION']) if j.is_delayed],
        'revenue_total': Invoice.objects.aggregate(t=Sum('total_amount'))['t'] or 0,
        'revenue_month': Invoice.objects.filter(created_at__gte=month_start).aggregate(t=Sum('total_amount'))['t'] or 0,
        'revenue_year': Invoice.objects.filter(created_at__gte=year_start).aggregate(t=Sum('total_amount'))['t'] or 0,
        'outstanding': Invoice.objects.aggregate(t=Sum('balance_due'))['t'] or 0,
        'payments_month': Payment.objects.filter(payment_date__gte=month_start).aggregate(t=Sum('amount'))['t'] or 0,
        'low_stock_items': [i for i in Inventory.objects.all() if i.is_low_stock],
        'total_inventory_value': sum(i.total_value for i in Inventory.objects.all()),
        'today': today,
    }
    return render(request, 'reports/index.html', context)
