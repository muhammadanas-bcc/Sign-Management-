from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
import uuid
from .models import Job
from .forms import JobForm


def generate_job_number():
    from datetime import date
    return f"{date.today().strftime('%Y%m')}-{str(uuid.uuid4())[:6].upper()}"


@login_required
def job_list(request):
    jobs = Job.objects.select_related('customer', 'created_by').prefetch_related('assigned_to').all()
    status_filter = request.GET.get('status', '')
    priority_filter = request.GET.get('priority', '')
    search = request.GET.get('q', '')

    if request.user.role == 'PRODUCTION':
        jobs = jobs.filter(assigned_to=request.user)
    elif request.user.role == 'INSTALLATION':
        jobs = jobs.filter(status__in=['READY_INSTALL', 'INSTALLED'])

    if status_filter:
        jobs = jobs.filter(status=status_filter)
    if priority_filter:
        jobs = jobs.filter(priority=priority_filter)
    if search:
        jobs = jobs.filter(title__icontains=search) | jobs.filter(job_number__icontains=search)

    return render(request, 'jobs/list.html', {
        'jobs': jobs,
        'status_choices': Job.STATUS_CHOICES,
        'priority_choices': Job.PRIORITY_CHOICES,
        'status_filter': status_filter,
        'priority_filter': priority_filter,
        'search': search,
    })


@login_required
def job_detail(request, pk):
    job = get_object_or_404(Job, pk=pk)
    return render(request, 'jobs/detail.html', {'job': job})


@login_required
def job_create(request):
    estimate_id = request.GET.get('estimate')
    initial = {}
    if estimate_id:
        from apps.estimates.models import Estimate
        try:
            estimate = Estimate.objects.get(pk=estimate_id)
            initial = {'customer': estimate.customer, 'estimate': estimate}
        except Estimate.DoesNotExist:
            pass

    form = JobForm(request.POST or None, initial=initial)
    if request.method == 'POST' and form.is_valid():
        job = form.save(commit=False)
        job.job_number = generate_job_number()
        job.created_by = request.user
        job.save()
        form.save_m2m()
        messages.success(request, f'Job {job.job_number} created successfully.')
        return redirect('jobs:detail', pk=job.pk)
    return render(request, 'jobs/form.html', {'form': form, 'title': 'Create New Job'})


@login_required
def job_update(request, pk):
    job = get_object_or_404(Job, pk=pk)
    form = JobForm(request.POST or None, instance=job)
    if request.method == 'POST' and form.is_valid():
        if form.cleaned_data.get('status') == 'COMPLETED' and not job.actual_completion:
            job.actual_completion = timezone.now().date()
            job.progress_percentage = 100
        form.save()
        messages.success(request, 'Job updated successfully.')
        return redirect('jobs:detail', pk=job.pk)
    return render(request, 'jobs/form.html', {'form': form, 'title': f'Edit Job: {job.title}', 'job': job})


@login_required
def job_update_status(request, pk):
    job = get_object_or_404(Job, pk=pk)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Job.STATUS_CHOICES):
            job.status = new_status
            if new_status == 'COMPLETED':
                job.actual_completion = timezone.now().date()
                job.progress_percentage = 100
            job.save()
            messages.success(request, f'Job status updated to {job.get_status_display()}.')
    return redirect('jobs:detail', pk=pk)
