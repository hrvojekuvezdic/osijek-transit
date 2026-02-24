from django.db import models
import uuid

class Complaint(models.Model):
    STATUS_CHOICES = [
        ('OPEN', 'Otvorena'),
        ('IN_PROGRESS', 'U tijeku'),
        ('RESOLVED', 'Riješena'),
    ]

    CATEGORY_CHOICES = [
        ('DELAY', 'Kašnjenje'),
        ('DRIVER', 'Vozač'),
        ('VEHICLE', 'Vozilo'),
        ('STATION', 'Stanica'),
        ('OTHER', 'Ostalo'),
    ]

    passenger = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.CASCADE,
        related_name='complaints'
    )
    assigned_admin = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='assigned_complaints'
    )

    title = models.CharField(max_length=200)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='OTHER')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='OPEN')

    room_name = models.CharField(max_length=100, unique=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.room_name:
            self.room_name = uuid.uuid4().hex
        super().save(*args, **kwargs)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Žalba #{self.id} — {self.passenger.username}"


class ComplaintMessage(models.Model):
    complaint = models.ForeignKey(Complaint, on_delete=models.CASCADE, related_name='messages')
    user = models.ForeignKey('accounts.CustomUser', on_delete=models.CASCADE)
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['timestamp']

    def __str__(self):
        return f"{self.user.username}: {self.message[:50]}"