from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Delay
from transit.models import FavoriteLine
from .forms import DelayForm
from django.contrib.auth.decorators import login_required
from accounts.models import CustomUser
from django.utils import timezone
from django.db import models

def delay_list(request):
    all_delays = Delay.objects.all().select_related('line', 'reported_by').order_by('-reported_at')

    active_delays = all_delays.filter(resolved=False)
    resolved_delays = all_delays.filter(resolved=True)

    active_grouped = {}
    for delay in active_delays:
        line_number = delay.line.number
        if line_number not in active_grouped:
            active_grouped[line_number] = {
                'line': delay.line,
                'delays': []
            }
        active_grouped[line_number]['delays'].append(delay)

    resolved_grouped = {}
    for delay in resolved_delays:
        line_number = delay.line.number
        if line_number not in resolved_grouped:
            resolved_grouped[line_number] = {
                'line': delay.line,
                'delays': []
            }
        resolved_grouped[line_number]['delays'].append(delay)

    active_sorted = sorted(active_grouped.values(), key=lambda x: x['line'].number)
    resolved_sorted = sorted(resolved_grouped.values(), key=lambda x: x['line'].number)

    context = {
        'active_grouped': active_sorted,
        'resolved_grouped': resolved_sorted,
    }
    return render(request, 'delays/list.html', context)


@login_required
def delay_create(request):
    if request.user.role not in [CustomUser.UserRole.DRIVER, CustomUser.UserRole.ADMIN]:
        messages.error(request, 'Nemate dozvolu za prijavljivanje kašnjenja.')
        return redirect('delays:list')

    if request.method == 'POST':
        form = DelayForm(request.POST)
        if form.is_valid():
            delay = form.save(commit=False)
            delay.reported_by = request.user
            delay.save()

            messages.success(
                request,
                f'Kašnjenje za liniju {delay.line.number} uspješno prijavljeno ({delay.delay_minutes} min)!'
            )
            return redirect('delays:list')
    else:
        form = DelayForm()

    return render(request, 'delays/form.html', {'form': form})


@login_required
def resolve(request, delay_id):
    delay = get_object_or_404(Delay, pk=delay_id)

    is_admin = request.user.role == CustomUser.UserRole.ADMIN
    is_reporter = delay.reported_by == request.user

    if not (is_admin or is_reporter):
        messages.error(request, 'Nemate dozvolu za otklanjanje ovog kašnjenja.')
        return redirect('delays:list')

    if request.method == 'POST':
        delay.resolved = True
        delay.resolved_at = timezone.now()
        delay.save()

        messages.success(request, f'Kašnjenje za liniju {delay.line.number} uspješno otklanjeno!')
        return redirect('delays:list')

    return redirect('delays:list')


def chat(request):
    return render(request, 'delays/chat.html')

def delay_detail(request, delay_id):
    delay = get_object_or_404(Delay, pk=delay_id)

    context = {
        'delay': delay,
    }
    return render(request, 'delays/detail.html', context)

@login_required
def delay_notifications(request):
    from django.utils import timezone
    now = timezone.now()

    favorite_lines = FavoriteLine.objects.filter(
        user=request.user
    ).values_list('line', flat=True)

    delays = Delay.objects.filter(
        line__in=favorite_lines,
        resolved=False,
        reported_at__lte=now
    ).filter(
        models.Q(estimated_resolution_time__isnull=True) |
        models.Q(estimated_resolution_time__gt=now)
    ).select_related('line')

    return render(request, 'includes/notifications.html', {
        'delays': delays
    })
