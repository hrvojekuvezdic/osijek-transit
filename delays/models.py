from django.db import models
from django.conf import settings
from transit.models import Line, Station
from django.utils import timezone
from datetime import timedelta

class Delay(models.Model):
    DELAY_TYPE_CHOICES = [
        ('MINOR', 'Manje kašnjenje'),
        ('MAJOR', 'Veće kašnjenje'),
        ('BREAKDOWN', 'Kvar'),
        ('ACCIDENT', 'Nesreća'),
    ]

    reported_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'DRIVER'}
    )

    line = models.ForeignKey(Line, on_delete=models.CASCADE)
    station = models.ForeignKey(Station, on_delete=models.CASCADE, null=True, blank=True)
    delay_type = models.CharField(max_length=20, choices=DELAY_TYPE_CHOICES)
    delay_minutes = models.PositiveIntegerField()
    description = models.TextField()
    reported_at = models.DateTimeField(auto_now_add=True)
    resolved = models.BooleanField(default=False)
    resolved_at = models.DateTimeField(null=True, blank=True)
    estimated_resolution_time = models.DateTimeField(null=True, blank=True)

    class Meta:
        # - means descending (newest reports first)
        ordering = ['-reported_at']

    def is_active_at(self, check_time):
        if self.resolved:
            return False

        if check_time < self.reported_at:
            return False

        if self.estimated_resolution_time and check_time > self.estimated_resolution_time:
            return False

        return True

    def __str__(self):
        return f"{self.line.number} - {self.delay_minutes} min ({self.reported_at.strftime('%H:%M')})"

class ChatMessage(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='chat_messages'
    )
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['timestamp']

    def __str__(self):
        return f"{self.user.username}: {self.message[:50]}"

    @classmethod
    def get_recent_messages(cls, hours=1):
        time_threshold = timezone.now() - timedelta(hours=hours)
        return cls.objects.filter(timestamp__gte=time_threshold).select_related('user')