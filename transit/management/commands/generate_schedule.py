# Python script and Django managemenet command which generates schedule for stations belonging to 
# a specified line and a specified direction and day type.

from django.core.management.base import BaseCommand
from transit.models import LineStation, Schedule
from datetime import time, timedelta, datetime, date


class Command(BaseCommand):
    help = 'Populate schedules for a line'

    def add_arguments(self, parser):
        parser.add_argument('line', type=str, help='Line number')
        parser.add_argument('direction', type=str, help='OUTBOUND or INBOUND')
        parser.add_argument('day_type', type=str, help='WEEKDAY, SATURDAY, or SUNDAY')

    def handle(self, *args, **options):
        LINE_NUMBER = options['line']
        DIRECTION = options['direction']
        DAY_TYPE = options['day_type']

        if DAY_TYPE == 'WEEKDAY' and DIRECTION == 'OUTBOUND':
            INTERVALS = [
                (time(4, 0), time(7, 0), 15),
                (time(7, 8), time(20, 0), 8),
                (time(20, 15), time(23, 45), 10),
            ]
        elif DAY_TYPE == 'WEEKDAY' and DIRECTION == 'INBOUND':
            INTERVALS = [
                (time(4, 15), time(7, 15), 15),
                (time(7, 23), time(20, 15), 8),
                (time(20, 30), time(23, 50), 10),
            ]
        elif DAY_TYPE == 'SATURDAY' and DIRECTION == 'OUTBOUND':
            INTERVALS = [
                (time(6, 0), time(7, 0), 15),
                (time(7, 8), time(20, 0), 10),
                (time(20, 15), time(23, 45), 15),
            ]
        elif DAY_TYPE == 'SATURDAY' and DIRECTION == 'INBOUND':
            INTERVALS = [
                (time(6, 15), time(7, 15), 15),
                (time(7, 23), time(20, 15), 10),
                (time(20, 35), time(23, 45), 20),
            ]
        elif DAY_TYPE == 'SUNDAY' and DIRECTION == 'OUTBOUND':
            INTERVALS = [
                (time(6, 0), time(23, 30), 15),
            ]
        elif DAY_TYPE == 'SUNDAY' and DIRECTION == 'INBOUND':
            INTERVALS = [
                (time(6, 15), time(23, 45), 15),
            ]
        else:
            self.stdout.write(self.style.ERROR('Define intervals for this combination'))
            return

        line_stations = LineStation.objects.filter(
            line__number=LINE_NUMBER,
            direction=DIRECTION
        ).order_by('order')

        if not line_stations.exists():
            self.stdout.write(self.style.ERROR(f'No stations found for Line {LINE_NUMBER} {DIRECTION}'))
            return

        deleted_count, _ = Schedule.objects.filter(
            line_station__in=line_stations,
            day_type=DAY_TYPE
        ).delete()
        self.stdout.write(self.style.WARNING(f'Deleted {deleted_count} existing schedules for Line {LINE_NUMBER} {DIRECTION} {DAY_TYPE}'))

        created = 0
        for ls in line_stations:
            offset = ls.order * 2
            for start, end, freq in INTERVALS:
                current = datetime.combine(date.today(), start)
                end_dt = datetime.combine(date.today(), end)
                while current < end_dt:
                    arrival = (current + timedelta(minutes=offset)).time()
                    Schedule.objects.create(
                        line_station=ls,
                        arrival_time=arrival,
                        day_type=DAY_TYPE
                    )
                    created += 1
                    current += timedelta(minutes=freq)

        self.stdout.write(self.style.SUCCESS(f'✓ Created {created} schedules for Line {LINE_NUMBER} {DIRECTION} {DAY_TYPE}'))