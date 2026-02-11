from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Delay
from .forms import DelayForm
from django.contrib.auth.decorators import login_required
from accounts.models import CustomUser

def delay_list(request):
    all_delays = Delay.objects.all().select_related('line', 'reported_by').order_by('-reported_at')

    active_delays = all_delays.filter(resolved=False)
    resolved_delays = all_delays.filter(resolved=True)

    context = {
        'active_delays': active_delays,
        'resolved_delays': resolved_delays,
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

def chat(request):
    return render(request, 'delays/chat.html')