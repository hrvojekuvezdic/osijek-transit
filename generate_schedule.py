import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'osijek_transit.settings')  # ← promijeni
django.setup()

from transit.models import LineStation, Schedule
from datetime import time, timedelta, datetime, date

LINE_NUMBER = '1'
DIRECTION = 'INBOUND'
DAY_TYPE = 'SUNDAY'

INTERVALS = [
    (time(4, 55), time(5, 25), 15),
    (time(5, 35), time(6, 5), 10),
    (time(6, 13), time(12, 45), 8),
    (time(13, 0), time(19, 0), 10),
    (time(19, 15), time(23, 45), 15),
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