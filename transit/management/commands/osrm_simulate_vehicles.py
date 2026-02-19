# Python script and Django managemenet command to simulate public transport traffic in real time using
# OSRM (Open Source Routing Machine) API which sends updates through WebSockets.

import time
import random
import math
from django.core.management.base import BaseCommand
from transit.models import Vehicle, Route, LineStation
from transit.scripts.osrm_utils import calculate_heading, calculate_speed_near_station
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync


class Command(BaseCommand):
    help = 'Simulate vehicle movement along OSRM routes with real-time WebSocket updates'

    def add_arguments(self, parser):
        parser.add_argument(
            '--speed',
            type=int,
            default=30,
            help='Average vehicle speed in km/h (default: 30)'
        )
        parser.add_argument(
            '--interval',
            type=int,
            default=2,
            help='Update interval in seconds (default: 2)'
        )
        parser.add_argument(
            '--loop',
            action='store_true',
            help='Loop vehicles back to start when they reach the end'
        )

    def handle(self, *args, **options):
        avg_speed = options['speed']
        interval = options['interval']
        loop_vehicles = options['loop']

        channel_layer = get_channel_layer()

        vehicles = Vehicle.objects.filter(status='ACTIVE').select_related('line')

        if not vehicles.exists():
            self.stdout.write(self.style.ERROR('No active vehicles found'))
            self.stdout.write('Create vehicles using Django admin or shell')
            return

        vehicle_positions = {}

        for idx, vehicle in enumerate(vehicles):
            route = Route.objects.filter(
                line=vehicle.line,
                direction='OUTBOUND'
            ).first()

            if not route or not route.waypoints:
                self.stdout.write(self.style.ERROR(f'No route found for {vehicle.vehicle_id}'))
                continue

            if vehicle.current_direction == 'INBOUND':
                waypoints = list(reversed(route.waypoints))
                self.stdout.write(f'✓ {vehicle.vehicle_id}: Using reversed route (INBOUND)')
            else:
                waypoints = route.waypoints

            line_stations = LineStation.objects.filter(
                line=vehicle.line,
                direction=vehicle.current_direction
            ).select_related('station').order_by('order')

            stations_waypoints = []
            for ls in line_stations:
                station_lat = float(ls.station.latitude)
                station_lng = float(ls.station.longitude)

                min_dist = float('inf')
                closest_idx = 0

                for i, wp in enumerate(waypoints):
                    dist = math.sqrt((wp['lat'] - station_lat)**2 + (wp['lng'] - station_lng)**2)
                    if dist < min_dist:
                        min_dist = dist
                        closest_idx = i

                stations_waypoints.append(closest_idx)

            time_gap_minutes = 8
            avg_distance_per_waypoint_km = 0.05
            distance_in_time_gap = (avg_speed / 60) * time_gap_minutes
            waypoint_gap = int(distance_in_time_gap / avg_distance_per_waypoint_km)

            start_index = (idx * waypoint_gap) % len(waypoints)

            vehicle_positions[vehicle.id] = {
                'vehicle': vehicle,
                'waypoints': waypoints,
                'current_index': start_index,
                'base_speed': random.uniform(avg_speed * 0.8, avg_speed * 1.2),
                'stations_waypoints': stations_waypoints,
                'station_wait_until': 0
            }

            self.stdout.write(
                f'{vehicle.vehicle_id}: Line {vehicle.line.number}, '
                f'{len(stations_waypoints)} stations, '
                f'Start at waypoint {start_index}/{len(waypoints)}, {vehicle.current_direction}'
            )

        if not vehicle_positions:
            self.stdout.write(self.style.ERROR('No vehicles have valid routes'))
            self.stdout.write('Generate routes first using: python manage.py generate_routes_osrm <line_number>')
            return

        self.stdout.write(self.style.SUCCESS(
            f'\n Simulation started for {len(vehicle_positions)} vehicle(s)'
        ))
        self.stdout.write(f'Average speed: {avg_speed} km/h')
        self.stdout.write(f'Update interval: {interval}s')
        self.stdout.write(f'Loop mode: {"ON" if loop_vehicles else "OFF"}')
        self.stdout.write('Press Ctrl+C to stop\n')

        update_count = 0

        try:
            while True:
                current_time = time.time()

                for vehicle_id, data in vehicle_positions.items():
                    vehicle = data['vehicle']
                    vehicle.refresh_from_db(fields=['driver', 'status'])

                    waypoints = data['waypoints']
                    current_index = data['current_index']
                    base_speed = data['base_speed']
                    stations_waypoints = data['stations_waypoints']
                    station_wait_until = data['station_wait_until']

                    if len(waypoints) < 2:
                        continue

                    if current_time < station_wait_until:
                        vehicle.speed = 0
                        vehicle.save(update_fields=['speed'])

                        async_to_sync(channel_layer.group_send)(
                            'vehicle_tracking',
                            {
                                'type': 'vehicle_update',
                                'vehicle_id': vehicle.vehicle_id,
                                'line': vehicle.line.number,
                                'line_name': vehicle.line.name,
                                'latitude': float(vehicle.latitude),
                                'longitude': float(vehicle.longitude),
                                'speed': 0.0,
                                'direction': vehicle.current_direction,
                                'status': vehicle.status,
                                'line_color': vehicle.line.color,
                                'driver': vehicle.driver.username if vehicle.driver else None,
                            }
                        )
                        continue

                    current_point = waypoints[current_index]

                    vehicle.latitude = current_point['lat']
                    vehicle.longitude = current_point['lng']

                    if current_index in stations_waypoints:
                        vehicle.speed = 0
                        data['station_wait_until'] = current_time + 20
                        self.stdout.write(f'{vehicle.vehicle_id}: Stopped at station (waypoint {current_index})')
                    else:
                        vehicle.speed = calculate_speed_near_station(
                            base_speed,
                            current_index,
                            waypoints,
                            stations_waypoints
                        )

                        vehicle.speed += random.uniform(-2, 2)
                        vehicle.speed = max(0, vehicle.speed)

                    next_index = (current_index + 1) % len(waypoints)
                    if current_index < len(waypoints) - 1 or loop_vehicles:
                        next_point = waypoints[next_index]
                        vehicle.heading = calculate_heading(current_point, next_point)

                    vehicle.save(update_fields=['latitude', 'longitude', 'speed', 'heading'])

                    async_to_sync(channel_layer.group_send)(
                        'vehicle_tracking',
                        {
                            'type': 'vehicle_update',
                            'vehicle_id': vehicle.vehicle_id,
                            'line': vehicle.line.number,
                            'line_name': vehicle.line.name,
                            'latitude': float(vehicle.latitude),
                            'longitude': float(vehicle.longitude),
                            'speed': float(round(vehicle.speed, 1)),
                            'direction': vehicle.current_direction,
                            'status': vehicle.status,
                            'line_color': vehicle.line.color,
                            'driver': vehicle.driver.username if vehicle.driver else None,
                        }
                    )

                    if loop_vehicles:
                        data['current_index'] = next_index
                    else:
                        if current_index < len(waypoints) - 1:
                            data['current_index'] = current_index + 1

                update_count += 1
                if update_count % 10 == 0:
                    self.stdout.write(f'[{update_count}] Updated {len(vehicle_positions)} vehicle(s)')

                time.sleep(interval)

        except KeyboardInterrupt:
            self.stdout.write(self.style.WARNING('\n Simulation stopped'))
            self.stdout.write(f'Total updates: {update_count}')
