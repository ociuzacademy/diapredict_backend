"""
Core App Admin Configuration

Register models for Django admin interface.
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    CustomUser, UserProfile, DoctorProfile,
    DoctorAvailability, TimeSlot, Appointment,
    Feedback, DiabetesPrediction
)


@admin.register(CustomUser)
class CustomUserAdmin(BaseUserAdmin):
    """
    Admin configuration for CustomUser model.
    """
    list_display = ['email', 'first_name', 'last_name', 'role', 'is_active', 'date_joined']
    list_filter = ['role', 'is_active', 'is_staff', 'date_joined']
    search_fields = ['email', 'first_name', 'last_name']
    ordering = ['-date_joined']
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'phone')}),
        ('Permissions', {'fields': ('role', 'is_active', 'is_staff', 'is_superuser')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'first_name', 'last_name', 'password1', 'password2', 'role'),
        }),
    )
    
    readonly_fields = ['date_joined', 'last_login']


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """
    Admin configuration for UserProfile model.
    """
    list_display = ['user', 'gender', 'city', 'blood_group', 'created_at']
    list_filter = ['gender', 'city', 'blood_group']
    search_fields = ['user__email', 'user__first_name', 'city']


@admin.register(DoctorProfile)
class DoctorProfileAdmin(admin.ModelAdmin):
    """
    Admin configuration for DoctorProfile model.
    """
    list_display = [
        'user', 'specialization', 'license_number',
        'approval_status', 'city', 'created_at'
    ]
    list_filter = ['approval_status', 'specialization', 'city']
    search_fields = ['user__email', 'user__first_name', 'license_number']
    readonly_fields = ['created_at', 'updated_at']
    
    actions = ['approve_doctors', 'reject_doctors']
    
    def approve_doctors(self, request, queryset):
        from django.utils import timezone
        updated = queryset.update(
            approval_status='APPROVED',
            approval_date=timezone.now()
        )
        # Activate user accounts
        for profile in queryset:
            profile.user.is_active = True
            profile.user.save()
        self.message_user(request, f'{updated} doctors approved.')
    approve_doctors.short_description = "Approve selected doctors"
    
    def reject_doctors(self, request, queryset):
        updated = queryset.update(approval_status='REJECTED')
        self.message_user(request, f'{updated} doctors rejected.')
    reject_doctors.short_description = "Reject selected doctors"


@admin.register(DoctorAvailability)
class DoctorAvailabilityAdmin(admin.ModelAdmin):
    """
    Admin configuration for DoctorAvailability model.
    """
    list_display = ['doctor', 'day_of_week', 'start_time', 'end_time', 'is_available']
    list_filter = ['day_of_week', 'is_available']


@admin.register(TimeSlot)
class TimeSlotAdmin(admin.ModelAdmin):
    """
    Admin configuration for TimeSlot model.
    """
    list_display = ['doctor', 'date', 'start_time', 'end_time', 'status']
    list_filter = ['status', 'date']
    search_fields = ['doctor__user__email']


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    """
    Admin configuration for Appointment model.
    """
    list_display = ['user', 'doctor', 'time_slot', 'status', 'booked_at']
    list_filter = ['status', 'booked_at']
    search_fields = ['user__email', 'doctor__user__email']


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    """
    Admin configuration for Feedback model.
    """
    list_display = ['appointment', 'rating', 'created_at']
    list_filter = ['rating', 'created_at']



@admin.register(DiabetesPrediction)
class DiabetesPredictionAdmin(admin.ModelAdmin):
    """
    Admin configuration for DiabetesPrediction model.
    """
    list_display = [
        'user', 'prediction_result', 'probability_score',
        'risk_level', 'created_at'
    ]
    list_filter = ['prediction_result', 'risk_level', 'created_at']
    search_fields = ['user__email']
    readonly_fields = ['created_at']
