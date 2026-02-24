from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import CustomUser, Agency, Area, Worker, PickupRequest, Complaint

# Register your models here.

@admin.register(CustomUser)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'plain_password', 'role', 'full_name', 'phone', 'is_staff')
    list_filter = ('role', 'is_staff', 'is_active')
    search_fields = ('username', 'email', 'full_name')
    
    # Add custom fields to fieldsets
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Custom Fields', {'fields': ('role', 'plain_password', 'phone', 'address', 'full_name')}),
    )
    
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Custom Fields', {'fields': ('role', 'plain_password', 'phone', 'address', 'full_name')}),
    )


@admin.register(Agency)
class AgencyAdmin(admin.ModelAdmin):
    list_display = ('agency_name', 'registration_number', 'contact_person', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('agency_name', 'registration_number', 'contact_person')
    filter_horizontal = ('assigned_areas',)


@admin.register(Area)
class AreaAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'pincode', 'created_at')
    list_filter = ('city',)
    search_fields = ('name', 'city', 'pincode')


@admin.register(Worker)
class WorkerAdmin(admin.ModelAdmin):
    list_display = ('name', 'agency', 'phone', 'assigned_area', 'is_active', 'created_at')
    list_filter = ('agency', 'is_active')
    search_fields = ('name', 'phone', 'email')


@admin.register(PickupRequest)
class PickupRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'area', 'agency', 'waste_type', 'status', 'scheduled_date', 'created_at')
    list_filter = ('status', 'waste_type', 'agency', 'area')
    search_fields = ('user__username', 'address')
    raw_id_fields = ('user', 'agency', 'worker')


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'subject', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('subject', 'description', 'user__username')


