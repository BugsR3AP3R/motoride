from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator


class RideOffer(models.Model):
    STATUS_PENDING         = 'pending'
    STATUS_NEGOTIATING     = 'negotiating'
    STATUS_ACCEPTED        = 'accepted'
    STATUS_DRIVER_EN_ROUTE = 'driver_en_route'
    STATUS_IN_PROGRESS     = 'in_progress'
    STATUS_COMPLETED       = 'completed'
    STATUS_CANCELLED       = 'cancelled'

    STATUS_CHOICES = [
        (STATUS_PENDING,         'En attente'),
        (STATUS_NEGOTIATING,     'Négociation'),
        (STATUS_ACCEPTED,        'Acceptée'),
        (STATUS_DRIVER_EN_ROUTE, 'Chauffeur en route'),
        (STATUS_IN_PROGRESS,     'En cours'),
        (STATUS_COMPLETED,       'Terminée'),
        (STATUS_CANCELLED,       'Annulée'),
    ]

    VEHICLE_ANY  = 'any'
    VEHICLE_MOTO = 'moto'
    VEHICLE_CAR  = 'car'
    VEHICLE_CHOICES = [('any', 'Moto ou voiture'), ('moto', 'Moto'), ('car', 'Voiture')]

    SCHEDULE_NOW       = 'now'
    SCHEDULE_SCHEDULED = 'scheduled'
    SCHEDULE_CHOICES   = [('now', 'Maintenant'), ('scheduled', 'Planifiée')]

    # Parties
    client = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='client_rides', limit_choices_to={'role': 'client'}
    )
    driver = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        related_name='driver_rides', null=True, blank=True,
        limit_choices_to={'role': 'driver'}
    )

    # Itinerary
    pickup_address  = models.CharField(max_length=300)
    pickup_lat      = models.FloatField()
    pickup_lng      = models.FloatField()
    dest_address    = models.CharField(max_length=300)
    dest_lat        = models.FloatField()
    dest_lng        = models.FloatField()

    # Pricing
    proposed_price  = models.PositiveIntegerField(validators=[MinValueValidator(50)])
    counter_price   = models.PositiveIntegerField(null=True, blank=True)
    final_price     = models.PositiveIntegerField(null=True, blank=True)

    # Meta
    vehicle_type    = models.CharField(max_length=5, choices=VEHICLE_CHOICES, default=VEHICLE_ANY)
    schedule        = models.CharField(max_length=10, choices=SCHEDULE_CHOICES, default=SCHEDULE_NOW)
    scheduled_at    = models.DateTimeField(null=True, blank=True)
    status          = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    distance_km     = models.FloatField(null=True, blank=True)
    duration_min    = models.IntegerField(null=True, blank=True)

    # Timestamps
    created_at      = models.DateTimeField(auto_now_add=True)
    accepted_at     = models.DateTimeField(null=True, blank=True)
    started_at      = models.DateTimeField(null=True, blank=True)
    completed_at    = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name        = 'Offre de course'
        verbose_name_plural = 'Offres de courses'
        ordering            = ['-created_at']

    def __str__(self):
        return f"Course #{self.pk} — {self.client.display_name} — {self.status}"

    @property
    def display_price(self):
        return self.final_price or self.proposed_price

    @property
    def status_color(self):
        return {
            'pending':         'warning',
            'negotiating':     'info',
            'accepted':        'success',
            'driver_en_route': 'primary',
            'in_progress':     'success',
            'completed':       'success',
            'cancelled':       'danger',
        }.get(self.status, 'secondary')

    @property
    def status_icon(self):
        return {
            'pending':         '⏳',
            'negotiating':     '💬',
            'accepted':        '✅',
            'driver_en_route': '🏍',
            'in_progress':     '🚀',
            'completed':       '🎉',
            'cancelled':       '❌',
        }.get(self.status, '❓')

    def is_active(self):
        return self.status in [
            self.STATUS_PENDING, self.STATUS_NEGOTIATING,
            self.STATUS_ACCEPTED, self.STATUS_DRIVER_EN_ROUTE,
            self.STATUS_IN_PROGRESS,
        ]


class RideRating(models.Model):
    ride        = models.ForeignKey(RideOffer, on_delete=models.CASCADE, related_name='ratings')
    from_user   = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='ratings_given')
    to_user     = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='ratings_received')
    score       = models.PositiveSmallIntegerField(choices=[(i, i) for i in range(1, 6)])
    comment     = models.TextField(blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [('ride', 'from_user')]
        verbose_name    = 'Évaluation'

    def __str__(self):
        return f"Note {self.score}/5 — Course #{self.ride_id}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Update recipient's average rating
        from django.db.models import Avg
        avg = RideRating.objects.filter(to_user=self.to_user).aggregate(a=Avg('score'))['a']
        self.to_user.rating = round(avg or 5.0, 2)
        self.to_user.save(update_fields=['rating'])
