from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Production, ProductionLog, ProductionPhoto, MaterialUsage
from apps.jobs.models import Job


@login_required
def production_list(request):
    if request.user.role == 'PRODUCTION':
        productions = Production.objects.filter(assigned_employees=request.user).select_related('job', 'job__customer')
    else:
        productions = Production.objects.select_related('job', 'job__customer').all()
    return render(request, 'production/list.html', {'productions': productions})


@login_required
def production_detail(request, pk):
    production = get_object_or_404(Production, pk=pk)
    logs = production.logs.select_related('logged_by').all()
    photos = production.photos.select_related('uploaded_by').all()
    usages = production.material_usages.select_related('material', 'recorded_by').all()
    return render(request, 'production/detail.html', {
        'production': production, 'logs': logs, 'photos': photos, 'usages': usages
    })


@login_required
def production_create(request, job_pk):
    job = get_object_or_404(Job, pk=job_pk)
    if hasattr(job, 'production'):
        messages.warning(request, 'Production record already exists for this job.')
        return redirect('production:detail', pk=job.production.pk)
    from apps.accounts.models import User
    if request.method == 'POST':
        production = Production.objects.create(job=job)
        employees = request.POST.getlist('employees')
        production.assigned_employees.set(employees)
        messages.success(request, 'Production record created.')
        return redirect('production:detail', pk=production.pk)
    employees = User.objects.filter(is_active=True, role__in=['PRODUCTION', 'PROJECT_MANAGER'])
    return render(request, 'production/create.html', {'job': job, 'employees': employees})


@login_required
def update_stage(request, pk):
    production = get_object_or_404(Production, pk=pk)
    if request.method == 'POST':
        new_stage = request.POST.get('stage')
        new_status = request.POST.get('status')
        notes = request.POST.get('notes', '')
        if new_stage:
            production.current_stage = new_stage
        if new_status:
            production.status = new_status
            if new_status == 'IN_PROGRESS' and not production.time_started:
                production.time_started = timezone.now()
            if new_status == 'COMPLETED':
                production.time_completed = timezone.now()
                production.job.status = 'QUALITY_CHECK'
                production.job.save()
        production.save()
        ProductionLog.objects.create(
            production=production,
            stage=new_stage or production.current_stage,
            action=f"Stage updated to {production.get_current_stage_display()}",
            notes=notes,
            logged_by=request.user
        )
        messages.success(request, 'Production updated.')
    return redirect('production:detail', pk=pk)


@login_required
def upload_photo(request, pk):
    production = get_object_or_404(Production, pk=pk)
    if request.method == 'POST' and request.FILES.get('photo'):
        ProductionPhoto.objects.create(
            production=production,
            photo=request.FILES['photo'],
            caption=request.POST.get('caption', ''),
            uploaded_by=request.user
        )
        messages.success(request, 'Photo uploaded.')
    return redirect('production:detail', pk=pk)


@login_required
def report_issue(request, pk):
    production = get_object_or_404(Production, pk=pk)
    if request.method == 'POST':
        production.status = 'ISSUE'
        production.issue_description = request.POST.get('issue', '')
        production.save()
        ProductionLog.objects.create(
            production=production,
            stage=production.current_stage,
            action='Issue Reported',
            notes=production.issue_description,
            logged_by=request.user
        )
        messages.warning(request, 'Issue reported.')
    return redirect('production:detail', pk=pk)
