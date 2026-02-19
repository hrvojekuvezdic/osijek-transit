from django.db import models
from accounts.models import CustomUser
from django.utils import timezone

class Line(models.Model):
    number = models.CharField(max_length=10, unique=True, verbose_name='Broj')
    name = models.CharField(max_length=100, verbose_name='Naziv')
    color = models.CharField(max_length=7, default='#000000', verbose_name='Boja')
    is_active = models.BooleanField(default=True, verbose_name='Aktivna?')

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
    name = models.CharField(max_length=100, verbose_name='Ime')
    latitude = models.DecimalField(max_digits=9, decimal_places=6, verbose_name='Širina')
    longitude = models.DecimalField(max_digits=9, decimal_places=6, verbose_name='Visina')
    address = models.CharField(max_length=200, verbose_name='Adresa (kvart)')

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} - {self.address}"


class LineStation(models.Model):
    class Direction(models.TextChoices):
        OUTBOUND = 'OUTBOUND', 'Polazak'
        INBOUND = 'INBOUND', 'Dolazak'

    line = models.ForeignKey(Line, on_delete=models.CASCADE, verbose_name='Linija')
    station = models.ForeignKey(Station, on_delete=models.CASCADE, verbose_name='Stanica')
    direction = models.CharField(max_length=10, choices=Direction.choices, verbose_name='Smjer')
    order = models.PositiveIntegerField(verbose_name='Poredak')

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

    driver = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='driven_vehicles',
        limit_choices_to={'role': 'DRIVER'}
    )
    driver_assigned_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Linija {self.line.number} - {self.vehicle_id}"


class InfoPanel(models.Model):
    PRIORITY_CHOICES = [
        ('LOW', 'Niska'),
        ('MEDIUM', 'Srednja'),
        ('HIGH', 'Visoka'),
    ]

    TYPE_CHOICES = [
        ('INFO', 'Informacija'),
        ('WARNING', 'Upozorenje'),
        ('MAINTENANCE', 'Održavanje'),
        ('EVENT', 'Događaj'),
    ]

    title = models.CharField(max_length=200, verbose_name='Naslov')
    description = models.TextField(verbose_name='Opis')
    info_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='INFO', verbose_name='Kategorija')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='MEDIUM', verbose_name='Prioritet')

    line = models.ForeignKey(Line, on_delete=models.CASCADE, null=True, blank=True, verbose_name='Linija')

    is_active = models.BooleanField(default=True, verbose_name='Aktivna?')
    start_date = models.DateTimeField(verbose_name='Početak')
    end_date = models.DateTimeField(null=True, blank=True, verbose_name='Kraj')

    created_by = models.ForeignKey('accounts.CustomUser', on_delete=models.SET_NULL, null=True, verbose_name='Stvorio')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-priority', '-created_at']

    def __str__(self):
        return f"{self.title} ({self.get_info_type_display()})"

    def is_currently_active(self):
        now = timezone.now()
        if not self.is_active:
            return False
        if now < self.start_date:
            return False
        if self.end_date and now > self.end_date:
            return False
        return True