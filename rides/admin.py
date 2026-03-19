from django.contrib import admin
from .models import RideOffer, RideRating


@admin.register(RideOffer)
class RideOfferAdmin(admin.ModelAdmin):
    list_display  = ('id', 'client', 'driver', 'status', 'proposed_price', 'final_price', 'vehicle_type', 'schedule', 'created_at')
    list_filter   = ('status', 'vehicle_type', 'schedule')
    search_fields = ('client__phone', 'driver__phone', 'pickup_address', 'dest_address')
    ordering      = ('-created_at',)
    readonly_fields = ('created_at', 'accepted_at', 'started_at', 'completed_at')

    actions = ['mark_completed']

    def mark_completed(self, request, queryset):
        from django.utils import timezone
        queryset.update(status='completed', completed_at=timezone.now())
    mark_completed.short_description = "Marquer comme terminées"


@admin.register(RideRating)
class RideRatingAdmin(admin.ModelAdmin):
    list_display  = ('ride', 'from_user', 'to_user', 'score', 'created_at')
    list_filter   = ('score',)
