from django.db import models
from accounts.models import CustomUser

class Line(models.Model):
    number = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=100)
    color = models.CharField(max_length=7, default='#000000')
    is_active = models.BooleanField(default=True)

    @property
    def has_active_delays(self):
        return self.delay_set.filter(resolved=False).exists()

    @property
    def get_active_delays(self):
        return self.delay_set.filter(resolved=False).order_by('-delay_minutes')

    @property
    def station_count(self):
        return self.linestation_set.values('station').distinct().count()

    class Meta:
        ordering = ['number']

    def __str__(self):
        return f"Linija {self.number} - {self.name}"

class Station(models.Model):
    name = models.CharField(max_length=100)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    address = models.CharField(max_length=200)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} - {self.address}"

# Previously, there were only Line and Station models, but to work with directions 
# there would need to be two stations for one physical station (one for each direction).
# Another problem is ordering of stations if they are duplicated. LineStation model solves
# both problems.
class LineStation(models.Model):
    class Direction(models.TextChoices):
        OUTBOUND = 'OUTBOUND', 'Polazak'
        INBOUND = 'INBOUND', 'Dolazak'

    line = models.ForeignKey(Line, on_delete=models.CASCADE)
    station = models.ForeignKey(Station, on_delete=models.CASCADE)
    direction = models.CharField(max_length=10, choices=Direction.choices)
    order = models.PositiveIntegerField()

    class Meta:
        ordering = ['line', 'direction', 'order']
        unique_together = ['line', 'station', 'direction']

    def __str__(self):
        return f"{self.line.number} - {self.station.name} ({self.get_direction_display()}) #{self.order}"

class Schedule(models.Model):
    DAY_TYPE_CHOICES = [
        ('WEEKDAY', 'Radni dan'),
        ('SATURDAY', 'Subota'),
        ('SUNDAY', 'Nedjelja/Praznik'),
    ]

    line_station = models.ForeignKey(LineStation, on_delete=models.CASCADE)
    arrival_time = models.TimeField()
    day_type = models.CharField(max_length=10, choices=DAY_TYPE_CHOICES)

    class Meta:
        ordering = ['line_station__line__number', 'line_station__order', 'day_type', 'arrival_time']

    def __str__(self):
        return f"{self.line_station.line.number} - {self.line_station.station.name} - {self.arrival_time} ({self.get_day_type_display()})"

class FavoriteLine(models.Model):
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE
    )
    line = models.ForeignKey(
        Line,
        on_delete=models.CASCADE
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'line']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.line.name}"

class FavoriteStation(models.Model):
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE
    )
    station = models.ForeignKey(
        Station,
        on_delete=models.CASCADE
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'station']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.station.name}"

class Route(models.Model):
    DIRECTION_CHOICES = [
        ('OUTBOUND', 'Outbound'),
        ('INBOUND', 'Inbound'),
    ]

    line = models.ForeignKey(Line, on_delete=models.CASCADE, related_name='routes')
    name = models.CharField(max_length=100)
    direction = models.CharField(max_length=10, choices=DIRECTION_CHOICES, default='OUTBOUND')

    waypoints = models.JSONField()  # [{"lat": 45.55, "lng": 18.69}, ...]

    distance = models.FloatField(null=True, blank=True)
    duration = models.FloatField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['line', 'direction']
        ordering = ['line', 'direction']

    def __str__(self):
        return f"{self.line.number} - {self.name} ({len(self.waypoints)} points)"


class Vehicle(models.Model):
    VEHICLE_STATUS = [
        ('ACTIVE', 'Active'),
        ('INACTIVE', 'Inactive'),
        ('MAINTENANCE', 'Maintenance'),
    ]

    vehicle_id = models.CharField(max_length=20, unique=True)
    line = models.ForeignKey(Line, on_delete=models.CASCADE, related_name='vehicles')
    status = models.CharField(max_length=20, choices=VEHICLE_STATUS, default='ACTIVE')

    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    last_updated = models.DateTimeField(auto_now=True)

    speed = models.FloatField(default=0.0)  # km/h
    heading = models.FloatField(default=0.0)  # degrees 0-360

    current_direction = models.CharField(
        max_length=10,
        choices=[('OUTBOUND', 'Outbound'), ('INBOUND', 'Inbound')],
        default='OUTBOUND'
    )

    def __str__(self):
        return f"{self.vehicle_id} - Line {self.line.number}"