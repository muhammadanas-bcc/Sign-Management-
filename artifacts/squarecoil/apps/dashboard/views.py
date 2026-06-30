from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count
from datetime import date, timedelta


@login_required
def dashboard_index(request):
    user = request.user
    role = user.role

    from apps.leads.models import Lead
    from apps.customers.models import Customer
    from apps.jobs.models import Job
    from apps.finance.models import Invoice, Payment
    from apps.inventory.models import Inventory
    from apps.production.models import Production
    from apps.installation.models import Installation
    from apps.notifications.models import Notification

    today = date.today()
    month_start = today.replace(day=1)
    thirty_days = today - timedelta(days=30)
    recent_notifications = Notification.objects.filter(user=user, is_read=False)[:5]

    context = {
        'today': today,
        'role': role,
        'recent_notifications': recent_notifications,
    }

    if role in ('BOSS', 'PROJECT_MANAGER', 'ADMIN'):
        context.update({
            'total_revenue': Invoice.objects.aggregate(t=Sum('total_amount'))['t'] or 0,
            'monthly_revenue': Invoice.objects.filter(created_at__gte=month_start).aggregate(t=Sum('total_amount'))['t'] or 0,
            'total_leads': Lead.objects.count(),
            'new_leads': Lead.objects.filter(status='NEW').count(),
            'total_customers': Customer.objects.count(),
            'total_jobs': Job.objects.count(),
            'jobs_in_progress': Job.objects.filter(status='PRODUCTION').count(),
            'jobs_completed': Job.objects.filter(status='COMPLETED').count(),
            'jobs_pending': Job.objects.filter(status='PENDING').count(),
            'jobs_delayed': [j for j in Job.objects.filter(status__in=['PENDING', 'APPROVED', 'PRODUCTION', 'MATERIAL_ORDERED']) if j.is_delayed],
            'outstanding_payments': Invoice.objects.aggregate(t=Sum('balance_due'))['t'] or 0,
            'recent_jobs': Job.objects.select_related('customer').order_by('-created_at')[:5],
            'recent_leads': Lead.objects.select_related('assigned_to').order_by('-created_at')[:5],
            'low_inventory': [i for i in Inventory.objects.all() if i.is_low_stock][:5],
            'upcoming_installations': Installation.objects.filter(
                installation_date__gte=today,
                status='SCHEDULED'
            ).select_related('job', 'job__customer').order_by('installation_date')[:5],
            'permits_pending': Job.objects.filter(permit_status='APPLIED').count(),
        })
        if role == 'BOSS':
            from apps.accounts.models import User
            context['total_users'] = User.objects.filter(is_active=True).count()
        template = 'dashboard/boss.html' if role == 'BOSS' else 'dashboard/project_manager.html'

    elif role == 'SALES':
        context.update({
            'new_leads': Lead.objects.filter(status='NEW').count(),
            'contacted_leads': Lead.objects.filter(status='CONTACTED').count(),
            'qualified_leads': Lead.objects.filter(status='QUALIFIED').count(),
            'won_leads': Lead.objects.filter(status='WON').count(),
            'my_leads': Lead.objects.filter(assigned_to=user).order_by('-created_at')[:8],
            'monthly_sales': Invoice.objects.filter(created_at__gte=month_start).aggregate(t=Sum('total_amount'))['t'] or 0,
            'follow_ups_due': Lead.objects.filter(next_follow_up__lte=today).count(),
            'recent_estimates': __import__('apps.estimates.models', fromlist=['Estimate']).Estimate.objects.filter(
                created_by=user
            ).order_by('-created_at')[:5],
        })
        template = 'dashboard/sales.html'

    elif role == 'PRODUCTION':
        context.update({
            'my_productions': Production.objects.filter(assigned_employees=user).select_related('job', 'job__customer').order_by('-updated_at')[:10],
            'in_progress': Production.objects.filter(status='IN_PROGRESS').count(),
            'issues': Production.objects.filter(status='ISSUE').count(),
            'completed_today': Production.objects.filter(status='COMPLETED', time_completed__date=today).count(),
        })
        template = 'dashboard/production.html'

    elif role == 'INSTALLATION':
        context.update({
            'my_installations': Installation.objects.filter(installation_team=user).select_related('job', 'job__customer').order_by('installation_date')[:10],
            'upcoming': Installation.objects.filter(installation_date__gte=today, status='SCHEDULED').count(),
            'completed': Installation.objects.filter(status='COMPLETED').count(),
        })
        template = 'dashboard/installation.html'

    elif role == 'FINANCE':
        context.update({
            'total_revenue': Invoice.objects.aggregate(t=Sum('total_amount'))['t'] or 0,
            'outstanding': Invoice.objects.aggregate(t=Sum('balance_due'))['t'] or 0,
            'paid_this_month': Payment.objects.filter(payment_date__gte=month_start).aggregate(t=Sum('amount'))['t'] or 0,
            'overdue_invoices': Invoice.objects.filter(status='OVERDUE').count(),
            'recent_invoices': Invoice.objects.select_related('job', 'job__customer').order_by('-created_at')[:8],
            'recent_payments': Payment.objects.select_related('invoice', 'invoice__job').order_by('-payment_date')[:8],
        })
        template = 'dashboard/finance.html'
    else:
        template = 'dashboard/boss.html'

    return render(request, template, context)
