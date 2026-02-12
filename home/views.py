from django.shortcuts import render
from transit.models import Line, Station, LineStation, Schedule
from delays.models import Delay
from transit.models import FavoriteLine, FavoriteStation
from django.utils import timezone
from datetime import datetime, timedelta, date


def apply_delay_home(schedule_time, line, current_date=None):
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


def home(request):
    favorite_lines_data = []
    if request.user.is_authenticated:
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

        favorite_line_ids = FavoriteLine.objects.filter(
            user=request.user
        ).values_list('line_id', flat=True)
        favorite_lines = Line.objects.filter(pk__in=favorite_line_ids)

        for line in favorite_lines:
            active_delay = Delay.objects.filter(
                line=line,
                resolved=False
            ).order_by('-delay_minutes').first()

            first_stations_outbound = LineStation.objects.filter(
                line=line,
                direction='OUTBOUND'
            ).select_related('station').order_by('order')[:3]

            first_stations_inbound = LineStation.objects.filter(
                line=line,
                direction='INBOUND'
            ).select_related('station').order_by('order')[:3]

            favorite_lines_data.append({
                'line': line,
                'active_delay': active_delay,
                'first_stations_outbound': [ls.station for ls in first_stations_outbound],
                'first_stations_inbound': [ls.station for ls in first_stations_inbound],
                'total_stations': line.station_count,
            })

    favorite_stations_data = []
    if request.user.is_authenticated:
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

        favorite_station_ids = FavoriteStation.objects.filter(
            user=request.user
        ).values_list('station_id', flat=True)
        favorite_stations = Station.objects.filter(pk__in=favorite_station_ids)

        for station in favorite_stations:
            line_stations = LineStation.objects.filter(
                station=station
            ).select_related('line').order_by('line__number', 'direction')

            lines_dict = {}
            for ls in line_stations:
                line_number = ls.line.number

                if line_number not in lines_dict:
                    lines_dict[line_number] = {
                        'line': ls.line,
                        'outbound': None,
                        'inbound': None,
                    }

                schedules_raw = Schedule.objects.filter(
                    line_station=ls,
                    day_type=day_type
                ).order_by('arrival_time')

                schedules_with_delay = []
                for schedule in schedules_raw:
                    delayed_time, delay_mins = apply_delay_home(schedule.arrival_time, ls.line, current_date)
                    schedules_with_delay.append({
                        'original_time': schedule.arrival_time,
                        'arrival_time': delayed_time,
                        'delay_minutes': delay_mins,
                    })

                next_schedules = [
                    s for s in schedules_with_delay
                    if s['arrival_time'] >= current_time
                ][:3]

                if not next_schedules:
                    next_schedules = schedules_with_delay[:3]

                if ls.direction == 'OUTBOUND':
                    lines_dict[line_number]['outbound'] = next_schedules
                else:
                    lines_dict[line_number]['inbound'] = next_schedules

            favorite_stations_data.append({
                'station': station,
                'lines': list(lines_dict.values()),
            })

    context = {
        'recent_delays': Delay.objects.filter(resolved=False).order_by('-reported_at')[:3],
        'lines': Line.objects.all()[:6],
        'total_lines': Line.objects.count(),
        'total_stations': Station.objects.count(),
        'active_delays_count': Delay.objects.filter(resolved=False).count(),
        'favorite_lines': favorite_lines_data,
        'favorite_stations': favorite_stations_data,
    }
    
    return render(request, 'home/home.html', context)
