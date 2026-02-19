"""
Admin App Serializers for DiaPredict Platform

Serializers for admin-specific operations.
"""
from rest_framework import serializers
from core_app.models import CustomUser, DoctorProfile, Appointment
from core_app.serializers import UserSerializer, DoctorProfileSerializer, AppointmentSerializer


class AdminUserListSerializer(serializers.ModelSerializer):
    """
    Serializer for listing all users (admin view).
    """
    full_name = serializers.SerializerMethodField()
    
    class Meta:
        model = CustomUser
        fields = [
            'id', 'email', 'first_name', 'last_name', 'full_name',
            'phone', 'role', 'is_active', 'date_joined'
        ]
    
    def get_full_name(self, obj):
        return obj.get_full_name()


class DoctorApprovalSerializer(serializers.Serializer):
    """
    Serializer for doctor approval/rejection.
    """
    action = serializers.ChoiceField(
        choices=['approve', 'reject'],
        required=True
    )
    rejection_reason = serializers.CharField(
        required=False,
        allow_blank=True,
        help_text="Required when rejecting a doctor"
    )
    
    def validate(self, attrs):
        if attrs['action'] == 'reject' and not attrs.get('rejection_reason'):
            raise serializers.ValidationError({
                'rejection_reason': "Rejection reason is required when rejecting a doctor"
            })
        return attrs


class PendingDoctorSerializer(serializers.ModelSerializer):
    """
    Serializer for pending doctor registrations.
    """
    user = UserSerializer(read_only=True)
    class Meta:
        model = DoctorProfile
        fields = [
            'id', 'user',
            'qualification', 'experience_years', 'license_number',
            'hospital_name', 'hospital_address', 'city', 'state',
            'pincode', 'consultation_fee', 'bio', 'profile_photo', 'created_at'
        ]


class ApprovedDoctorSerializer(serializers.ModelSerializer):
    """
    Serializer for approved doctors with approval details.
    """
    user = UserSerializer(read_only=True)
    class Meta:
        model = DoctorProfile
        fields = [
            'id', 'user',
            'qualification', 'experience_years', 'license_number',
            'hospital_name', 'city', 'consultation_fee',
            'approval_status', 'approval_date', 'created_at'
        ]


class RejectedDoctorSerializer(serializers.ModelSerializer):
    """
    Serializer for rejected doctors with rejection reason.
    """
    user = UserSerializer(read_only=True)
    class Meta:
        model = DoctorProfile
        fields = [
            'id', 'user',
            'qualification', 'license_number', 'hospital_name', 'city',
            'approval_status', 'rejection_reason', 'created_at'
        ]


class AdminAppointmentSerializer(serializers.ModelSerializer):
    """
    Serializer for admin view of all appointments.
    """
    user_name = serializers.SerializerMethodField()
    user_email = serializers.EmailField(source='user.email', read_only=True)
    doctor_name = serializers.SerializerMethodField()
    doctor_email = serializers.EmailField(source='doctor.user.email', read_only=True)
    appointment_date = serializers.DateField(source='time_slot.date', read_only=True)
    appointment_time = serializers.TimeField(source='time_slot.start_time', read_only=True)
    status_display = serializers.CharField(
        source='get_status_display',
        read_only=True
    )
    
    class Meta:
        model = Appointment
        fields = [
            'id', 'user', 'user_name', 'user_email',
            'doctor', 'doctor_name', 'doctor_email',
            'appointment_date', 'appointment_time',
            'status', 'status_display', 'reason',
            'booked_at'
        ]
    
    def get_user_name(self, obj):
        return obj.user.get_full_name()
    
    def get_doctor_name(self, obj):
        return obj.doctor.user.get_full_name()


class DashboardStatsSerializer(serializers.Serializer):
    """
    Serializer for admin dashboard statistics.
    """
    total_users = serializers.IntegerField()
    total_doctors = serializers.IntegerField()
    pending_doctors = serializers.IntegerField()
    approved_doctors = serializers.IntegerField()
    rejected_doctors = serializers.IntegerField()
    total_appointments = serializers.IntegerField()
    pending_appointments = serializers.IntegerField()
    completed_appointments = serializers.IntegerField()
    total_predictions = serializers.IntegerField()
