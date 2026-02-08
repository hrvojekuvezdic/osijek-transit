from django.shortcuts import render, get_object_or_404
from .models import Line, LineStation, Schedule, Station
from delays.models import Delay
from django.utils import timezone
from datetime import datetime, timedelta, date


def apply_delay(schedule_time, line, current_date=None):

    if current_date is None:
        current_date = date.today()

    active_delays = Delay.objects.filter(
        line=line,
        resolved=False
    ).order_by('-delay_minutes')

    schedule_datetime = datetime.combine(current_date, schedule_time)
    schedule_datetime_aware = timezone.make_aware(
        schedule_datetime,
        timezone.get_current_timezone()
    )

    for delay in active_delays:
        if delay.is_active_at(schedule_datetime_aware):
            delayed_datetime = schedule_datetime + timedelta(minutes=delay.delay_minutes)
            return delayed_datetime.time(), delay.delay_minutes

    return schedule_time, 0


def line_list(request):
    lines = Line.objects.all()
    context = {
        'lines': lines,
    }
    return render(request, 'transit/line_list.html', context)


def line_detail(request, line_id):
    line = get_object_or_404(Line, pk=line_id)

    now = timezone.localtime(timezone.now())
    current_time = now.time()
    current_date = now.date()
    weekday = now.weekday()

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

    active_delay = Delay.objects.filter(
        line=line,
        resolved=False
    ).order_by('-reported_at').first()

    stations_data = []
    for ls in line_stations:
        next_schedules_raw = Schedule.objects.filter(
            line_station=ls,
            day_type=day_type,
            arrival_time__gte=current_time
        ).order_by('arrival_time')[:3]

        if not next_schedules_raw.exists():
            next_schedules_raw = Schedule.objects.filter(
                line_station=ls,
                day_type=day_type
            ).order_by('arrival_time')[:3]

        next_schedules = []
        for schedule in next_schedules_raw:
            delayed_time, delay_mins = apply_delay(schedule.arrival_time, line, current_date)
            next_schedules.append({
                'original_time': schedule.arrival_time,
                'arrival_time': delayed_time,
                'delay_minutes': delay_mins,
            })

        stations_data.append({
            'line_station': ls,
            'station': ls.station,
            'next_arrivals': next_schedules,
        })

    context = {
        'line': line,
        'stations_data': stations_data,
        'direction': direction,
        'current_time': current_time,
        'active_delay': active_delay,
    }

    return render(request, 'transit/line_detail.html', context)


def station_detail(request, station_id):
    station = get_object_or_404(Station, pk=station_id)

    now = timezone.localtime(timezone.now())
    current_time = now.time()
    current_date = now.date()
    weekday = now.weekday()

    if weekday < 5:
        day_type = 'WEEKDAY'
    elif weekday == 5:
        day_type = 'SATURDAY'
    else:
        day_type = 'SUNDAY'

    line_stations = LineStation.objects.filter(
        station=station
    ).select_related('line').order_by('line__number', 'direction')

    lines_dict = {}
    for ls in line_stations:
        line_number = ls.line.number

        if line_number not in lines_dict:
            active_delays = Delay.objects.filter(
                line=ls.line,
                resolved=False
            ).order_by('-delay_minutes')

            lines_dict[line_number] = {
                'line': ls.line,
                'outbound': None,
                'inbound': None,
                'active_delays': active_delays,
            }

        next_schedules_raw = Schedule.objects.filter(
            line_station=ls,
            day_type=day_type,
            arrival_time__gte=current_time
        ).order_by('arrival_time')[:5]

        if not next_schedules_raw.exists():
            next_schedules_raw = Schedule.objects.filter(
                line_station=ls,
                day_type=day_type
            ).order_by('arrival_time')[:5]

        next_schedules = []
        for schedule in next_schedules_raw:
            delayed_time, delay_mins = apply_delay(schedule.arrival_time, ls.line, current_date)
            next_schedules.append({
                'original_time': schedule.arrival_time,
                'arrival_time': delayed_time,
                'delay_minutes': delay_mins,
            })

        all_schedules_raw = Schedule.objects.filter(
            line_station=ls,
            day_type=day_type
        ).order_by('arrival_time')

        all_schedules = []
        for schedule in all_schedules_raw:
            delayed_time, delay_mins = apply_delay(schedule.arrival_time, ls.line, current_date)
            all_schedules.append({
                'original_time': schedule.arrival_time,
                'arrival_time': delayed_time,
                'delay_minutes': delay_mins,
            })

        direction_data = {
            'line_station': ls,
            'direction': ls.get_direction_display(),
            'next_arrivals': next_schedules,
            'all_schedules': all_schedules,
        }

        if ls.direction == 'OUTBOUND':
            lines_dict[line_number]['outbound'] = direction_data
        else:
            lines_dict[line_number]['inbound'] = direction_data

    lines_data = list(lines_dict.values())

    context = {
        'station': station,
        'lines_data': lines_data,
        'current_time': current_time,
        'day_type': day_type,
    }

    return render(request, 'transit/station_detail.html', context)
