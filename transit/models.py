from django.db import models

class Line(models.Model):
    number = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=100)
    color = models.CharField(max_length=7, default='#000000')
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['number']

    def __str__(self):
        return f"Linija {self.number} - {self.name}"
    
class Station(models.Model):
    DIRECTION_CHOICES = [
        ('OUTBOUND', 'Polazak'),
        ('INBOUND', 'Povratak'),
    ]

    line = models.ForeignKey(Line, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    direction = models.CharField(max_length=10, choices=DIRECTION_CHOICES)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    address = models.CharField(max_length=200)
    order = models.PositiveIntegerField()

    class Meta:
        ordering = ['line', 'direction', 'order']
        unique_together = ['line', 'direction', 'order']

    def __str__(self):
        return f"[Linija {self.line.number}] {self.name}"
    
class Schedule(models.Model):
    DAY_TYPE_CHOICES = [
        ('WEEKDAY', 'Radni dan'),
        ('SATURDAY', 'Subota'),
        ('SUNDAY', 'Nedjelja/Praznik'),
    ]

    station = models.ForeignKey(Station, on_delete=models.CASCADE)
    arrival_time = models.TimeField()
    day_type = models.CharField(max_length=10, choices=DAY_TYPE_CHOICES)

    class Meta:
        ordering = ['station', 'day_type', 'arrival_time']

    def __str__(self):
        return f"{self.station.line.number} - {self.station.name} - {self.arrival_time} ({self.day_type})"