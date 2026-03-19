from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, DriverProfile


class DriverProfileInline(admin.StackedInline):
    model = DriverProfile
    can_delete = False
    extra = 0


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    fieldsets = (
        (None, {'fields': ('phone', 'password')}),
        ('Infos', {'fields': ('first_name', 'last_name', 'role', 'avatar', 'id_card')}),
        ('Statut', {'fields': ('is_verified', 'credits', 'rating', 'total_rides')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Dates', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {'classes': ('wide',), 'fields': ('phone', 'first_name', 'last_name', 'role', 'password1', 'password2')}),
    )
    list_display  = ('phone', 'first_name', 'last_name', 'role', 'is_verified', 'credits', 'rating')
    list_filter   = ('role', 'is_verified', 'is_active')
    search_fields = ('phone', 'first_name', 'last_name')
    ordering      = ('-date_joined',)
    inlines       = [DriverProfileInline]


@admin.register(DriverProfile)
class DriverProfileAdmin(admin.ModelAdmin):
    list_display  = ('user', 'vehicle_type', 'vehicle_model', 'vehicle_plate', 'is_available')
    list_filter   = ('vehicle_type', 'is_available')
    search_fields = ('user__phone', 'vehicle_plate', 'vehicle_model')
