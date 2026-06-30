from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Installation, InstallationPhoto
from .forms import InstallationForm


@login_required
def installation_list(request):
    if request.user.role == 'INSTALLATION':
        installations = Installation.objects.filter(installation_team=request.user).select_related('job', 'job__customer')
    else:
        installations = Installation.objects.select_related('job', 'job__customer').all()
    status_filter = request.GET.get('status', '')
    if status_filter:
        installations = installations.filter(status=status_filter)
    return render(request, 'installation/list.html', {
        'installations': installations,
        'status_choices': Installation.STATUS_CHOICES,
        'status_filter': status_filter,
    })


@login_required
def installation_detail(request, pk):
    installation = get_object_or_404(Installation, pk=pk)
    photos = installation.photos.select_related('uploaded_by').all()
    return render(request, 'installation/detail.html', {'installation': installation, 'photos': photos})


@login_required
def installation_create(request):
    form = InstallationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        installation = form.save()
        messages.success(request, 'Installation scheduled.')
        return redirect('installation:detail', pk=installation.pk)
    return render(request, 'installation/form.html', {'form': form, 'title': 'Schedule Installation'})


@login_required
def installation_update(request, pk):
    installation = get_object_or_404(Installation, pk=pk)
    form = InstallationForm(request.POST or None, instance=installation)
    if request.method == 'POST' and form.is_valid():
        inst = form.save()
        if inst.status == 'COMPLETED' and not inst.completion_date:
            inst.completion_date = timezone.now()
            inst.job.status = 'INSTALLED'
            inst.job.save()
            inst.save()
        messages.success(request, 'Installation updated.')
        return redirect('installation:detail', pk=installation.pk)
    return render(request, 'installation/form.html', {'form': form, 'title': 'Update Installation', 'installation': installation})


@login_required
def upload_photo(request, pk):
    installation = get_object_or_404(Installation, pk=pk)
    if request.method == 'POST' and request.FILES.get('photo'):
        InstallationPhoto.objects.create(
            installation=installation,
            photo=request.FILES['photo'],
            caption=request.POST.get('caption', ''),
            uploaded_by=request.user
        )
        messages.success(request, 'Photo uploaded.')
    return redirect('installation:detail', pk=pk)
