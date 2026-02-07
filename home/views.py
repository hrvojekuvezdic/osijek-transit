from django.shortcuts import render
from transit.models import Line, Station
from delays.models import Delay

def home(request):
    context = {
        'recent_delays': Delay.objects.filter(status='ACTIVE').order_by('-reported_at')[:3],
        
        'lines': Line.objects.all()[:6],
        
        'total_lines': Line.objects.count(),
        'total_stations': Station.objects.count(),
        'active_delays_count': Delay.objects.filter(status='ACTIVE').count(),
    }
    
    return render(request, 'home/home.html', context)
