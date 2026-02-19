import uuid
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Complaint, ComplaintMessage
from .forms import ComplaintForm


@login_required
def complaint_create(request):
    if request.user.role != 'PASSENGER':
        return redirect('home:home')

    existing = Complaint.objects.filter(
        passenger=request.user,
        status__in=['OPEN', 'IN_PROGRESS']
    ).first()

    if existing:
        return redirect('complaints:chat', complaint_id=existing.id)

    if request.method == 'POST':
        form = ComplaintForm(request.POST)
        if form.is_valid():
            complaint = form.save(commit=False)
            complaint.passenger = request.user
            complaint.save()
            messages.success(request, 'Žalba uspješno poslana!')
            return redirect('complaints:chat', complaint_id=complaint.id)
    else:
        form = ComplaintForm()

    return render(request, 'complaints/complaint_create.html', {'form': form})


@login_required
def complaint_list(request):
    if request.user.role != 'ADMIN':
        return redirect('home:home')

    open_complaints = Complaint.objects.filter(
        status='OPEN'
    ).select_related('passenger')

    in_progress_complaints = Complaint.objects.filter(
        status='IN_PROGRESS',
        assigned_admin=request.user
    ).select_related('passenger')

    return render(request, 'complaints/complaint_list.html', {
        'open_complaints': open_complaints,
        'in_progress_complaints': in_progress_complaints,
    })


@login_required
def complaint_take(request, complaint_id):
    if request.user.role != 'ADMIN':
        return redirect('home:home')

    complaint = get_object_or_404(Complaint, pk=complaint_id, status='OPEN')

    if complaint.status != 'OPEN':
        messages.error(request, 'Žalba je već preuzeta.')
        return redirect('complaints:list')

    complaint.assigned_admin = request.user
    complaint.status = 'IN_PROGRESS'
    complaint.save()

    messages.success(request, f'Preuzeli ste žalbu #{complaint.id}.')
    return redirect('complaints:chat', complaint_id=complaint.id)


@login_required
def complaint_resolve(request, complaint_id):
    complaint = get_object_or_404(Complaint, pk=complaint_id)

    is_assigned_admin = request.user.role == 'ADMIN' and complaint.assigned_admin == request.user
    is_owner = complaint.passenger == request.user

    if not (is_assigned_admin or is_owner):
        return redirect('home:home')

    complaint.status = 'RESOLVED'
    complaint.save()

    messages.success(request, 'Žalba je zatvorena.')

    if request.user.role == 'ADMIN':
        return redirect('complaints:list')
    return redirect('home:home')


@login_required
def complaint_chat(request, complaint_id):
    complaint = get_object_or_404(Complaint, pk=complaint_id)

    is_owner = complaint.passenger == request.user
    is_assigned_admin = complaint.assigned_admin == request.user

    if not (is_owner or is_assigned_admin):
        return redirect('home:home')

    return render(request, 'complaints/complaint_chat.html', {
        'complaint': complaint,
    })

@login_required
def complaint_my(request):
    if request.user.role != 'PASSENGER':
        return redirect('home:home')

    complaints = Complaint.objects.filter(
        passenger=request.user
    ).order_by('-created_at')

    return render(request, 'complaints/complaint_my.html', {
        'complaints': complaints,
    })
