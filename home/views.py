from django.shortcuts import render
from transit.models import Line, Station
from delays.models import Delay
from transit.models import FavoriteLine, FavoriteStation

def home(request):
    favorite_lines = []
    if request.user.is_authenticated:
        favorite_line_ids = FavoriteLine.objects.filter(
            user=request.user
        ).values_list('line_id', flat=True)
        favorite_lines = Line.objects.filter(pk__in=favorite_line_ids)

    favorite_stations = []
    if request.user.is_authenticated:
        favorite_station_ids = FavoriteStation.objects.filter(
            user=request.user
        ).values_list('station_id', flat=True)
        favorite_stations = Station.objects.filter(pk__in=favorite_station_ids)

    context = {
        'recent_delays': Delay.objects.filter(resolved=False).order_by('-reported_at')[:3],
        
        'lines': Line.objects.all()[:6],
        
        'total_lines': Line.objects.count(),
        'total_stations': Station.objects.count(),
        'active_delays_count': Delay.objects.filter(resolved=False).count(),
        'favorite_lines': favorite_lines,
        'favorite_stations': favorite_stations,
    }
    
    return render(request, 'home/home.html', context)
