import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'osijek_transit.settings')  # ← promijeni
django.setup()

from transit.models import LineStation, Schedule
from datetime import time, timedelta, datetime, date

LINE_NUMBER = '1'
DIRECTION = 'OUTBOUND'
DAY_TYPE = 'WEEKDAY'

INTERVALS = [
    (time(4, 55), time(6, 5), 10),
    (time(6, 13), time(19, 33), 8),
    (time(19, 45), time(21, 35), 10),
    (time(21, 50), time(22, 35), 15),
]

line_stations = LineStation.objects.filter(
    line__number=LINE_NUMBER,
    direction=DIRECTION
).order_by('order')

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
            current += timedelta(minutes=freq)

total = Schedule.objects.filter(
    line_station__line__number=LINE_NUMBER,
    line_station__direction=DIRECTION,
    day_type=DAY_TYPE
).count()