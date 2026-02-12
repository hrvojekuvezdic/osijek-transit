# Python script and Django managemenet command that generates route using OSRM (Open Source Routing Machine)
# based on data from stations (each station has stored values for latitude and longitude).

from django.core.management.base import BaseCommand
from transit.models import Route, Line, LineStation
from transit.scripts.osrm_utils import get_route_from_osrm, interpolate_route_points


class Command(BaseCommand):
    help = 'Generate routes using OSRM API'

    def add_arguments(self, parser):
        parser.add_argument('line_number', type=str, help='Line number')
        parser.add_argument('--points', type=int, default=200, help='Number of points on the route')
        parser.add_argument('--direction', type=str, default='OUTBOUND', choices=['OUTBOUND', 'INBOUND'], help='Route direction (default: OUTBOUND)')

    def handle(self, *args, **options):
        line_number = options['line_number']
        direction = options['direction']
        num_points = options['points']

        try:
            line = Line.objects.get(number=line_number)
        except Line.DoesNotExist:
            self.stdout.write(self.style.ERROR(f'Line {line_number} does not exist'))
            return

        line_stations = LineStation.objects.filter(
            line=line,
            direction=direction
        ).select_related('station').order_by('order')

        if line_stations.count() < 2:
            self.stdout.write(self.style.ERROR(
                f'Line {line_number} must have atleast 2 stations for direction {direction}'
            ))
            return

        waypoints = []
        for line_station in line_stations:
            station = line_station.station
            if station.latitude and station.longitude:
                waypoints.append((
                    float(station.latitude),
                    float(station.longitude)
                ))

        self.stdout.write(f'Fetching route from OSRM-a for {len(waypoints)} stations...')

        try:
            route_data = get_route_from_osrm(waypoints, overview='full')

            self.stdout.write(self.style.SUCCESS(
                f'Route fetched: {len(route_data["coordinates"])} coordinates, '
                f'{route_data["distance"]/1000:.2f} km, '
                f'{route_data["duration"]/60:.1f} min'
            ))

            interpolated_points = interpolate_route_points(
                route_data['coordinates'],
                num_points=num_points
            )

            route, created = Route.objects.update_or_create(
                line=line,
                direction=direction,
                defaults={
                    'name': f'Ruta {line.name} ({direction})',
                    'waypoints': interpolated_points,
                    'distance': route_data['distance'],
                    'duration': route_data['duration']
                }
            )

            action = 'Created' if created else 'Updated'
            self.stdout.write(self.style.SUCCESS(
                f'{action} route with {len(interpolated_points)} points'
            ))

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error: {str(e)}'))
