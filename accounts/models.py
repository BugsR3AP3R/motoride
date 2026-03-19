from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class User(AbstractUser):
    ROLE_CLIENT = 'client'
    ROLE_DRIVER = 'driver'
    ROLE_CHOICES = [(ROLE_CLIENT, 'Client'), (ROLE_DRIVER, 'Chauffeur')]

    username  = None  # use phone as username
    phone     = models.CharField(max_length=20, unique=True)
    role      = models.CharField(max_length=10, choices=ROLE_CHOICES, default=ROLE_CLIENT)
    avatar    = models.ImageField(upload_to='avatars/', null=True, blank=True)
    id_card   = models.ImageField(upload_to='documents/id/', null=True, blank=True)
    is_verified = models.BooleanField(default=False)
    credits   = models.PositiveIntegerField(default=5)
    rating    = models.FloatField(default=5.0, validators=[MinValueValidator(1), MaxValueValidator(5)])
    total_rides = models.PositiveIntegerField(default=0)

    USERNAME_FIELD  = 'phone'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'

    def __str__(self):
        return f"{self.get_full_name()} ({self.phone}) — {self.role}"

    @property
    def display_name(self):
        return self.get_full_name() or self.phone

    def check_verification(self):
        """Auto-verify if all required docs are uploaded."""
        if self.role == self.ROLE_CLIENT:
            if self.id_card:
                self.is_verified = True
        elif self.role == self.ROLE_DRIVER:
            driver = getattr(self, 'driver_profile', None)
            if driver and self.id_card and driver.license_photo and driver.vehicle_photo:
                self.is_verified = True
        self.save(update_fields=['is_verified'])


class DriverProfile(models.Model):
    VEHICLE_MOTO = 'moto'
    VEHICLE_CAR  = 'car'
    VEHICLE_CHOICES = [(VEHICLE_MOTO, 'Moto'), (VEHICLE_CAR, 'Voiture')]

    user          = models.OneToOneField(User, on_delete=models.CASCADE, related_name='driver_profile')
    vehicle_type  = models.CharField(max_length=5, choices=VEHICLE_CHOICES, default=VEHICLE_MOTO)
    vehicle_model = models.CharField(max_length=100)
    vehicle_plate = models.CharField(max_length=20)
    vehicle_photo = models.ImageField(upload_to='documents/vehicles/', null=True, blank=True)
    license_number= models.CharField(max_length=50)
    license_photo = models.ImageField(upload_to='documents/licenses/', null=True, blank=True)
    is_available  = models.BooleanField(default=False)
    current_lat   = models.FloatField(null=True, blank=True)
    current_lng   = models.FloatField(null=True, blank=True)
    created_at    = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Profil Chauffeur'

    def __str__(self):
        return f"{self.user.display_name} — {self.vehicle_type} {self.vehicle_model}"
