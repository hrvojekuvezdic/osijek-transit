from django.shortcuts import render

from .models import Delay

def delay_list(request):
    all_delays = Delay.objects.all().select_related('line', 'reported_by').order_by('-reported_at')

    active_delays = all_delays.filter(resolved=False)
    resolved_delays = all_delays.filter(resolved=True)

    context = {
        'active_delays': active_delays,
        'resolved_delays': resolved_delays,
    }
    return render(request, 'delays/delay_list.html', context)

def delay_create(request):
    pass