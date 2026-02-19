from django.shortcuts import render, get_object_or_404, redirect, reverse
from .models import Line, LineStation, Schedule, Station, FavoriteLine, FavoriteStation, Route, InfoPanel, Vehicle
from delays.models import Delay
from django.utils import timezone
from datetime import datetime, timedelta, date
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from accounts.models import CustomUser
from django.db.models import Q
from .forms import InfoPanelForm, LineForm, StationForm, AddStationToLineForm, RegenerateScheduleForm, AssignVehicleForm, VehicleForm
from django.core.management import call_command
from io import StringIO
from django.template.loader import render_to_string
from weasyprint import HTML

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

    favorite_line_ids = []
    if request.user.is_authenticated:
        favorite_line_ids = FavoriteLine.objects.filter(
            user=request.user
        ).values_list('line_id', flat=True)

    context = {
        'lines': lines,
        'favorite_line_ids': list(favorite_line_ids),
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
    search_query = request.GET.get('search', '').strip()

    line_stations = LineStation.objects.filter(
        line=line,
        direction=direction
    ).select_related('station').order_by('order')

    if search_query:
        line_stations = line_stations.filter(
            station__name__icontains=search_query
        )

    active_delay = Delay.objects.filter(
        line=line,
        resolved=False
    ).order_by('-delay_minutes').first()

    stations_data = []
    for ls in line_stations:
        all_schedules_raw = Schedule.objects.filter(
            line_station=ls,
            day_type=day_type
        ).order_by('arrival_time')

        all_schedules_with_delay = []
        for schedule in all_schedules_raw:
            delayed_time, delay_mins = apply_delay(schedule.arrival_time, line, current_date)
            all_schedules_with_delay.append({
                'original_time': schedule.arrival_time,
                'arrival_time': delayed_time,
                'delay_minutes': delay_mins,
            })

        next_schedules = [
            s for s in all_schedules_with_delay
            if s['arrival_time'] >= current_time
        ][:3]

        if not next_schedules:
            next_schedules = all_schedules_with_delay[:3]

        stations_data.append({
            'line_station': ls,
            'station': ls.station,
            'next_arrivals': next_schedules,
        })

    is_favorite = False
    if request.user.is_authenticated:
        is_favorite = FavoriteLine.objects.filter(user=request.user, line=line).exists()

    favorite_station_ids = []
    if request.user.is_authenticated:
        favorite_station_ids = FavoriteStation.objects.filter(
            user=request.user
        ).values_list('station_id', flat=True)

    context = {
        'line': line,
        'stations_data': stations_data,
        'direction': direction,
        'current_time': current_time,
        'active_delay': active_delay,
        'is_favorite': is_favorite,
        'favorite_station_ids': list(favorite_station_ids),
        'search_query': search_query,
    }

    return render(request, 'transit/line_detail.html', context)


def station_detail(request, station_id):
    station = get_object_or_404(Station, pk=station_id)

    now = timezone.localtime(timezone.now())
    current_time = now.time()
    current_date = now.date()
    weekday = now.weekday()

    if weekday < 5:
        current_day_type = 'WEEKDAY'
    elif weekday == 5:
        current_day_type = 'SATURDAY'
    else:
        current_day_type = 'SUNDAY'

    line_stations = LineStation.objects.filter(
        station=station
    ).select_related('line').order_by('line__number', 'direction')

    lines_dict = {}
    for ls in line_stations:
        line_number = ls.line.number

        if line_number not in lines_dict:
            active_delay = Delay.objects.filter(
                line=ls.line,
                resolved=False
            ).order_by('-delay_minutes').first()

            lines_dict[line_number] = {
                'line': ls.line,
                'outbound': None,
                'inbound': None,
                'active_delay': active_delay,
            }

        all_schedules_raw_current = Schedule.objects.filter(
            line_station=ls,
            day_type=current_day_type
        ).order_by('arrival_time')

        all_schedules_with_delay_current = []
        for schedule in all_schedules_raw_current:
            delayed_time, delay_mins = apply_delay(schedule.arrival_time, ls.line, current_date)
            all_schedules_with_delay_current.append({
                'original_time': schedule.arrival_time,
                'arrival_time': delayed_time,
                'delay_minutes': delay_mins,
            })

        next_schedules = [
            s for s in all_schedules_with_delay_current
            if s['arrival_time'] >= current_time
        ][:5]

        if not next_schedules:
            next_schedules = all_schedules_with_delay_current[:5]

        all_day_types = {}
        for dtype in ['WEEKDAY', 'SATURDAY', 'SUNDAY']:
            schedules_raw = Schedule.objects.filter(
                line_station=ls,
                day_type=dtype
            ).order_by('arrival_time')

            schedules_with_delay = []
            for schedule in schedules_raw:
                delayed_time, delay_mins = apply_delay(schedule.arrival_time, ls.line, current_date)
                schedules_with_delay.append({
                    'original_time': schedule.arrival_time,
                    'arrival_time': schedule.arrival_time,
                    'delay_minutes': 0,
                })

            all_day_types[dtype] = schedules_with_delay

        direction_data = {
            'line_station': ls,
            'direction': ls.get_direction_display(),
            'next_arrivals': next_schedules,
            'all_schedules': all_schedules_with_delay_current,
            'all_day_types': all_day_types,
        }

        if ls.direction == 'OUTBOUND':
            lines_dict[line_number]['outbound'] = direction_data
        else:
            lines_dict[line_number]['inbound'] = direction_data

    lines_data = list(lines_dict.values())

    is_favorite = False
    if request.user.is_authenticated:
        is_favorite = FavoriteStation.objects.filter(
            user=request.user,
            station=station
        ).exists()

    if weekday < 5:
        current_day_type = 'RADNI DAN'
    elif weekday == 5:
        current_day_type = 'SUBOTA'
    else:
        current_day_type = 'NEDJELJA / BLAGDAN'

    context = {
        'station': station,
        'lines_data': lines_data,
        'current_time': current_time,
        'day_type': current_day_type,
        'is_favorite': is_favorite,
    }

    return render(request, 'transit/station_detail.html', context)


@login_required
def toggle_line_favorite(request, line_id):
    line = get_object_or_404(Line, pk=line_id)

    if request.method == "POST" and request.user.role == CustomUser.UserRole.PASSENGER:
        favorite = FavoriteLine.objects.filter(user=request.user, line=line).first()

        if favorite:
            favorite.delete()
            messages.info(request, "Linija uklonjena iz favorita.")
        else:
            FavoriteLine.objects.create(
                user=request.user,
                line=line
            )
            messages.success(request, "Linija dodana u favorite!")

    # since it is possible to favorite on both line list and line detail page,
    # this way it can be decided dynamically where to redirect back to
    return redirect(request.META.get('HTTP_REFERER', reverse('transit:line_list')))


@login_required
def toggle_station_favorite(request, station_id):
    station = get_object_or_404(Station, pk=station_id)

    if request.user.role != 'PASSENGER':
        return redirect(request.META.get('HTTP_REFERER', reverse('transit:line_list')))

    if request.method == "POST":
        favorite = FavoriteStation.objects.filter(user=request.user, station=station).first()

        if favorite:
            favorite.delete()
            messages.info(request, f"Stanica {station.name} uklonjena iz favorita.")
        else:
            FavoriteStation.objects.create(
                user=request.user,
                station=station
            )
            messages.success(request, f"Stanica {station.name} dodana u favorite!")

    return redirect(request.META.get('HTTP_REFERER', reverse('transit:line_list')))


def tracking(request):
    return render(request, 'transit/tracking.html')


def get_line_routes(request, line_number):
    try:
        line = Line.objects.get(number=line_number)
        routes = Route.objects.filter(line=line)

        routes_data = []
        for route in routes:
            routes_data.append({
                'direction': route.direction,
                'waypoints': route.waypoints,
                'distance': route.distance,
                'duration': route.duration
            })

        return JsonResponse({
            'line': line_number,
            'routes': routes_data
        })
    except Line.DoesNotExist:
        return JsonResponse({'error': 'Line not found'}, status=404)


def info_panel(request):
    now = timezone.now()

    active_infos = InfoPanel.objects.filter(
        is_active=True,
        start_date__lte=now
    ).filter(
        Q(end_date__isnull=True) | Q(end_date__gte=now)
    ).select_related('line', 'created_by').order_by('-priority', '-created_at')

    context = {
        'infos': active_infos,
    }
    return render(request, 'transit/info_panel.html', context)

def info_detail(request, info_id):
    info = get_object_or_404(
        InfoPanel.objects.select_related('line', 'created_by'),
        pk=info_id
    )

    related_infos = InfoPanel.objects.filter(
        is_active=True,
        line=info.line
    ).exclude(pk=info_id).order_by('-priority', '-created_at')[:3]

    context = {
        'info': info,
        'related_infos': related_infos,
    }
    return render(request, 'transit/info_detail.html', context)


@login_required
def info_create(request):
    if request.user.role != CustomUser.UserRole.ADMIN:
        return redirect('transit:info_panel')

    if request.method == 'POST':
        form = InfoPanelForm(request.POST)
        if form.is_valid():
            info = form.save(commit=False)
            info.created_by = request.user
            info.save()
            messages.success(request, 'Obavijest uspješno kreirana!')
            return redirect('transit:info_panel')
    else:
        form = InfoPanelForm()

    return render(request, 'transit/info_form.html', {'form': form})


@login_required
def info_delete(request, info_id):
    if request.user.role != CustomUser.UserRole.ADMIN:
        return redirect('transit:info_panel')

    info = get_object_or_404(InfoPanel, pk=info_id)

    if request.method == 'POST':
        info.delete()
        messages.success(request, 'Obavijest uspješno obrisana!')
        return redirect('transit:info_panel')

    return redirect('transit:info_panel')


@login_required
def line_create(request):
    if request.user.role != CustomUser.UserRole.ADMIN:
        return redirect('transit:line_list')

    if request.method == 'POST':
        form = LineForm(request.POST)
        if form.is_valid():
            line = form.save()
            messages.success(request, f'Linija {line.number} uspješno kreirana!')
            return redirect('transit:line_list')
    else:
        form = LineForm()

    return render(request, 'transit/line_form.html', {'form': form, 'action': 'create'})


@login_required
def line_edit(request, line_id):
    if request.user.role != CustomUser.UserRole.ADMIN:
        return redirect('transit:line_list')

    line = get_object_or_404(Line, pk=line_id)

    if request.method == 'POST':
        form = LineForm(request.POST, instance=line)
        if form.is_valid():
            form.save()
            messages.success(request, f'Linija {line.number} uspješno ažurirana!')
            return redirect('transit:line_detail', line.number)
    else:
        form = LineForm(instance=line)

    return render(request, 'transit/line_form.html', {'form': form, 'action': 'edit', 'line': line})


@login_required
def line_delete(request, line_id):
    if request.user.role != CustomUser.UserRole.ADMIN:
        return redirect('transit:line_list')

    line = get_object_or_404(Line, pk=line_id)

    if request.method == 'POST':
        line_number = line.number
        line.delete()
        messages.success(request, f'Linija {line_number} uspješno obrisana!')
        return redirect('transit:line_list')

    return redirect('transit:line_list')


@login_required
def station_add_to_line(request, line_id):
    if request.user.role != CustomUser.UserRole.ADMIN:
        return redirect('transit:line_detail', line_id=line_id)

    line = get_object_or_404(Line, pk=line_id)

    if request.method == 'POST':
        form = AddStationToLineForm(request.POST)
        if form.is_valid():
            station = form.cleaned_data.get('existing_station')
            direction = form.cleaned_data['direction']
            new_order = form.cleaned_data['order']

            if not station:
                station = Station.objects.create(
                    name=form.cleaned_data['name'],
                    address=form.cleaned_data['address'],
                    latitude=form.cleaned_data['latitude'],
                    longitude=form.cleaned_data['longitude']
                )

            if LineStation.objects.filter(line=line, station=station, direction=direction).exists():
                messages.warning(request, f'Stanica {station.name} već postoji na liniji {line.number} u smjeru {direction}. Potrebno je ponovno generirati rute')

            existing_at_order = LineStation.objects.filter(
                line=line,
                direction=direction,
                order=new_order
            ).exists()

            if existing_at_order:
                stations_to_shift = LineStation.objects.filter(
                    line=line,
                    direction=direction,
                    order__gte=new_order
                ).order_by('-order')

                for ls in stations_to_shift:
                    ls.order += 1
                    ls.save()

            LineStation.objects.create(
                line=line,
                station=station,
                direction=direction,
                order=new_order
            )

            messages.success(request, f'Stanica {station.name} uspješno dodana na liniju {line.number} na poziciju {new_order}!')
            return redirect('transit:line_detail', line_id=line.id)
    else:
        last_order_outbound = LineStation.objects.filter(
            line=line, direction='OUTBOUND'
        ).order_by('-order').first()
        last_order_inbound = LineStation.objects.filter(
            line=line, direction='INBOUND'
        ).order_by('-order').first()

        next_order = max(
            last_order_outbound.order + 1 if last_order_outbound else 1,
            last_order_inbound.order + 1 if last_order_inbound else 1
        )

        form = AddStationToLineForm(initial={'order': next_order})

    context = {
        'form': form,
        'line': line,
    }
    return render(request, 'transit/station_add_to_line_form.html', context)


@login_required
def station_edit(request, station_id):
    if request.user.role != CustomUser.UserRole.ADMIN:
        return redirect('transit:station_detail', station_id=station_id)

    station = get_object_or_404(Station, pk=station_id)

    line_station = LineStation.objects.filter(station=station).select_related('line').first()
    line = line_station.line if line_station else None

    if request.method == 'POST':
        form = StationForm(request.POST, instance=station)
        if form.is_valid():
            form.save()
            messages.success(request, f'Stanica {station.name} uspješno ažurirana!')
            return redirect('transit:station_detail', station_id=station.id)
    else:
        form = StationForm(instance=station)

    return render(request, 'transit/station_form.html', {
        'form': form,
        'action': 'edit',
        'station': station,
        'line': line
    })


@login_required
def station_delete(request, station_id):
    if request.user.role != CustomUser.UserRole.ADMIN:
        return redirect('transit:station_detail', station_id=station_id)

    station = get_object_or_404(Station, pk=station_id)

    if request.method == 'POST':
        station_name = station.name

        line_stations_to_delete = LineStation.objects.filter(station=station)

        affected_lines = []
        for ls in line_stations_to_delete:
            affected_lines.append({
                'line': ls.line,
                'direction': ls.direction,
                'deleted_order': ls.order
            })

        station.delete()

        for item in affected_lines:
            stations_to_shift = LineStation.objects.filter(
                line=item['line'],
                direction=item['direction'],
                order__gt=item['deleted_order']
            ).order_by('order')

            for ls in stations_to_shift:
                ls.order -= 1
                ls.save()

        messages.success(request, f'Stanica {station_name} uspješno obrisana!')
        messages.warning(request, f'Potrebno je regenerirati raspored za {len(affected_lines)} linija/smjerova.')

        return redirect('transit:line_list')

    return redirect('transit:station_detail', station_id=station_id)


@login_required
def regenerate_schedules(request, station_id):
    if request.user.role != CustomUser.UserRole.ADMIN:
        return redirect('transit:station_detail', station_id=station_id)

    station = get_object_or_404(Station, pk=station_id)

    if request.method == 'POST':
        form = RegenerateScheduleForm(request.POST, station=station)
        if form.is_valid():
            line = form.cleaned_data['line']
            direction = form.cleaned_data['direction']
            day_type = form.cleaned_data['day_type']

            try:
                deleted_count = Schedule.objects.filter(
                    line_station__line=line,
                    line_station__direction=direction,
                    day_type=day_type
                ).delete()[0]

                out = StringIO()
                call_command(
                    'populate_schedules',
                    line.number,
                    direction,
                    day_type,
                    stdout=out
                )

                day_type_display = dict(Schedule.DAY_TYPE_CHOICES)[day_type]
                direction_display = dict(LineStation.DIRECTION_CHOICES)[direction]

                messages.success(
                    request,
                    f'Raspored regeneriran za liniju {line.number} ({direction_display}, {day_type_display})! '
                    f'Obrisano {deleted_count} scheduleova.'
                )

                return redirect('transit:station_detail', station_id=station.id)

            except Exception as e:
                messages.error(request, f'Greška: {str(e)}')
    else:
        form = RegenerateScheduleForm(station=station)

    context = {
        'form': form,
        'station': station,
    }
    return render(request, 'transit/regenerate_schedule_form.html', context)

def station_schedule_to_pdf(request, station_id):
    station = get_object_or_404(Station, pk=station_id)

    line_stations = (
        LineStation.objects
        .filter(station=station)
        .select_related('line')
        .order_by('line__number', 'direction')
    )

    lines_dict = {}

    for ls in line_stations:
        line_number = ls.line.number

        if line_number not in lines_dict:
            lines_dict[line_number] = {
                'line': ls.line,
                'outbound': {
                    'WEEKDAY': [],
                    'SATURDAY': [],
                    'SUNDAY': [],
                },
                'inbound': {
                    'WEEKDAY': [],
                    'SATURDAY': [],
                    'SUNDAY': [],
                }
            }

        for dtype in ['WEEKDAY', 'SATURDAY', 'SUNDAY']:
            schedules = (
                Schedule.objects
                .filter(line_station=ls, day_type=dtype)
                .order_by('arrival_time')
            )

            if ls.direction == 'OUTBOUND':
                lines_dict[line_number]['outbound'][dtype] = schedules
            else:
                lines_dict[line_number]['inbound'][dtype] = schedules

    context = {
        "station": station,
        "lines_data": lines_dict.values(),
        "hours": range(4, 25),
        "day_map": [
            ("Radni dan", "WEEKDAY"),
            ("Subota", "SATURDAY"),
            ("Nedjelja i blagdani", "SUNDAY"),
        ],
    }

    html_string = render_to_string(
        'transit/station_schedule_to_pdf.html',
        context
    )

    pdf = HTML(
        string=html_string,
        base_url=request.build_absolute_uri()
    ).write_pdf()

    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = (
        f'attachment; filename="raspored_{station.name}.pdf"'
    )

    return response

@login_required
def vehicle_assign(request):
    if not request.user.role == 'DRIVER':
        return redirect('home:home')

    my_vehicle = Vehicle.objects.filter(driver=request.user).first()

    if request.method == 'POST':
        if 'release' in request.POST:
            Vehicle.objects.filter(driver=request.user).update(
                driver=None,
                driver_assigned_at=None
            )
            messages.success(request, 'Vozilo uspješno oslobođeno.')
            return redirect('transit:vehicle_assign')

        form = AssignVehicleForm(request.POST)
        if form.is_valid():
            vehicle = form.cleaned_data['vehicle']

            Vehicle.objects.filter(driver=request.user).update(
                driver=None,
                driver_assigned_at=None
            )

            vehicle.driver = request.user
            vehicle.driver_assigned_at = timezone.now()
            vehicle.status = 'ACTIVE'
            vehicle.save()

            messages.success(request, f'Preuzeli ste vozilo {vehicle.vehicle_id}.')
            return redirect('transit:vehicle_assign')
    else:
        form = AssignVehicleForm()

    return render(request, 'transit/vehicle_assign.html', {
        'my_vehicle': my_vehicle,
        'form': form,
    })

@login_required
def vehicle_list(request):
    if request.user.role not in ('DRIVER', 'ADMIN'):
        return redirect('home:home')

    vehicles = Vehicle.objects.select_related('line', 'driver').order_by('line__number', 'vehicle_id')

    return render(request, 'transit/vehicle_list.html', {
        'vehicles': vehicles,
        'total_count': vehicles.count(),
        'active_count': vehicles.filter(status='ACTIVE').count(),
        'with_driver_count': vehicles.filter(driver__isnull=False).count(),
    })

@login_required
def vehicle_create(request):
    if request.user.role != 'ADMIN':
        return redirect('home:home')

    if request.method == 'POST':
        form = VehicleForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, f'Vozilo uspješno dodano.')
            return redirect('transit:vehicle_list')
    else:
        form = VehicleForm()

    return render(request, 'transit/vehicle_form.html', {'form': form})


@login_required
def vehicle_delete(request, vehicle_id):
    if request.user.role != 'ADMIN':
        return redirect('home:home')

    vehicle = get_object_or_404(Vehicle, pk=vehicle_id)

    if request.method == 'POST':
        vehicle_name = vehicle.vehicle_id
        vehicle.delete()
        messages.success(request, f'Vozilo {vehicle_name} uspješno obrisano.')
        return redirect('transit:vehicle_list')

    return redirect('transit:vehicle_list')
