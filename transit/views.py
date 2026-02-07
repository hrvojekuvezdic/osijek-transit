from django.shortcuts import render
from .models import Line, LineStation, Schedule, Station
from django.utils import timezone
from django.shortcuts import get_object_or_404

def line_list(request):
    lines = Line.objects.all()
    context = {
        'lines': lines,
    }
    return render(request, 'transit/line_list.html', context)

def line_detail(request, line_id):
    line = Line.objects.get(id=line_id)

    now = timezone.localtime(timezone.now())
    current_time = now.time()
    weekday = now.weekday()  # 0=Monday, 6=Sunday
    if weekday < 5:
        day_type = 'WEEKDAY'
    elif weekday == 5:
        day_type = 'SATURDAY'
    else:
        day_type = 'SUNDAY'

    direction = request.GET.get('direction', 'OUTBOUND')
    line_stations = LineStation.objects.filter(
        line=line,
        direction=direction
    ).select_related('station').order_by('order')

    stations_data = []
    for ls in line_stations:
        next_schedules = Schedule.objects.filter(
            line_station=ls,
            day_type=day_type,
            arrival_time__gte=current_time
        ).order_by('arrival_time')[:3]

        if not next_schedules.exists():
            next_schedules = Schedule.objects.filter(
                line_station=ls,
                day_type=day_type
            ).order_by('arrival_time')[:3]

        stations_data.append({
            'line_station': ls,
            'station': ls.station,
            'next_arrivals': list(next_schedules),
        })

    context = {
        'line': line,
        'stations_data': stations_data,
        'direction': direction,
        'current_time': current_time,
    }

    return render(request, 'transit/line_detail.html', context)

def station_detail(request, station_id):
    station = get_object_or_404(Station, pk=station_id)

    now = timezone.localtime(timezone.now())
    current_time = now.time()
    weekday = now.weekday()

    if weekday < 5:
        day_type = 'WEEKDAY'
    elif weekday == 5:
        day_type = 'SATURDAY'
    else:
        day_type = 'SUNDAY'

    line_stations = LineStation.objects.filter(
        station=station
    ).select_related('line').order_by('line__number', 'direction', 'order')

    lines_data = []
    for ls in line_stations:
        next_schedules = Schedule.objects.filter(
            line_station=ls,
            day_type=day_type,
            arrival_time__gte=current_time
        ).order_by('arrival_time')[:5]

        if not next_schedules.exists():
            next_schedules = Schedule.objects.filter(
                line_station=ls,
                day_type=day_type
            ).order_by('arrival_time')[:5]

        all_schedules = Schedule.objects.filter(
            line_station=ls,
            day_type=day_type
        ).order_by('arrival_time')

        lines_data.append({
            'line_station': ls,
            'line': ls.line,
            'direction': ls.get_direction_display(),
            'next_arrivals': list(next_schedules),
            'all_schedules': list(all_schedules),
        })

    context = {
        'station': station,
        'lines_data': lines_data,
        'current_time': current_time,
        'day_type': day_type,
    }

    return render(request, 'transit/station_detail.html', context)
