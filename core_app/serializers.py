"""
Core App Serializers for DiaPredict Platform

Serializers for all core models including users, doctors,
appointments, feedback, and predictions.
"""
from rest_framework import serializers
from django.db.models import Avg, Count
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from .models import (
    CustomUser, UserProfile, DoctorProfile,
    DoctorAvailability, TimeSlot, Appointment,
    Feedback, DiabetesPrediction, XGBoostPrediction
)



# ============ Authentication Serializers ============

class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration.
    """
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    password_confirm = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'}
    )
    
    class Meta:
        model = CustomUser
        fields = [
            'email', 'password', 'password_confirm',
            'first_name', 'last_name', 'phone'
        ]
        extra_kwargs = {
            'first_name': {'required': True},
            'last_name': {'required': True},
        }
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({
                'password_confirm': "Passwords don't match."
            })
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = CustomUser.objects.create_regular_user(**validated_data)
        return user


class DoctorRegistrationSerializer(serializers.ModelSerializer):
    """
    Serializer for doctor registration.
    Creates user with DOCTOR role and doctor profile.
    """
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    password_confirm = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'}
    )
    
    # Doctor profile fields

    qualification = serializers.CharField(required=True)
    experience_years = serializers.IntegerField(required=True, min_value=0)
    license_number = serializers.CharField(required=True)
    hospital_name = serializers.CharField(required=False, allow_blank=True)
    hospital_address = serializers.CharField(required=False, allow_blank=True)
    city = serializers.CharField(required=True)
    state = serializers.CharField(required=False, allow_blank=True)
    pincode = serializers.CharField(required=False, allow_blank=True)
    consultation_fee = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        required=False
    )
    bio = serializers.CharField(required=False, allow_blank=True)
    
    class Meta:
        model = CustomUser
        fields = [
            'email', 'password', 'password_confirm',
            'first_name', 'last_name', 'phone',
            'qualification', 'experience_years',
            'license_number', 'hospital_name', 'hospital_address',
            'city', 'state', 'pincode', 'consultation_fee', 'bio'
        ]
        extra_kwargs = {
            'first_name': {'required': True},
            'last_name': {'required': True},
        }
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({
                'password_confirm': "Passwords don't match."
            })
        
        # Check if license number is unique
        if DoctorProfile.objects.filter(license_number=attrs.get('license_number')).exists():
            raise serializers.ValidationError({
                'license_number': "A doctor with this license number already exists."
            })
        
        return attrs
    
    def create(self, validated_data):
        # Extract profile data
        profile_data = {
            'specialization': 'DIABETOLOGIST',
            'qualification': validated_data.pop('qualification'),
            'experience_years': validated_data.pop('experience_years'),
            'license_number': validated_data.pop('license_number'),
            'hospital_name': validated_data.pop('hospital_name', ''),
            'hospital_address': validated_data.pop('hospital_address', ''),
            'city': validated_data.pop('city'),
            'state': validated_data.pop('state', ''),
            'pincode': validated_data.pop('pincode', ''),
            'consultation_fee': validated_data.pop('consultation_fee', 0.00),
            'bio': validated_data.pop('bio', ''),
        }
        
        validated_data.pop('password_confirm')
        
        # Create doctor user (inactive until approved)
        user = CustomUser.objects.create_doctor(**validated_data)
        
        # Create doctor profile
        DoctorProfile.objects.create(user=user, **profile_data)
        
        return user


class LoginSerializer(serializers.Serializer):
    """
    Serializer for user login.
    """
    email = serializers.EmailField(required=True)
    password = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'}
    )
    
    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')
        
        if email and password:
            user = authenticate(
                request=self.context.get('request'),
                username=email,
                password=password
            )
            
            if not user:
                raise serializers.ValidationError(
                    "Invalid email or password.",
                    code='authorization'
                )
            
            if not user.is_active:
                if user.role == 'DOCTOR':
                    raise serializers.ValidationError(
                        "Your doctor account is pending approval.",
                        code='authorization'
                    )
                raise serializers.ValidationError(
                    "Account is disabled.",
                    code='authorization'
                )
        else:
            raise serializers.ValidationError(
                "Email and password are required.",
                code='authorization'
            )
        
        attrs['user'] = user
        return attrs


# ============ User Serializers ============

class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for CustomUser model.
    """
    full_name = serializers.SerializerMethodField()
    
    class Meta:
        model = CustomUser
        fields = [
            'id', 'email', 'first_name', 'last_name', 'full_name',
            'phone', 'role', 'is_active', 'date_joined'
        ]
        read_only_fields = ['id', 'role', 'is_active', 'date_joined']
    
    def get_full_name(self, obj):
        return obj.get_full_name()


class UserProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for UserProfile model.
    """
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = UserProfile
        fields = [
            'id', 'user', 'date_of_birth', 'gender', 'address',
            'city', 'state', 'pincode', 'emergency_contact',
            'blood_group', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class UserProfileUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for updating user profile.
    """
    class Meta:
        model = UserProfile
        fields = [
            'date_of_birth', 'gender', 'address', 'city',
            'state', 'pincode', 'emergency_contact', 'blood_group'
        ]


# ============ Doctor Serializers ============

class DoctorProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for DoctorProfile model.
    """
    user = UserSerializer(read_only=True)
    approval_status_display = serializers.CharField(
        source='get_approval_status_display',
        read_only=True
    )
    average_rating = serializers.SerializerMethodField()
    rating_count = serializers.SerializerMethodField()
    
    class Meta:
        model = DoctorProfile
        fields = [
            'id', 'user',
            'qualification', 'experience_years', 'license_number',
            'hospital_name', 'hospital_address', 'city', 'state',
            'pincode', 'consultation_fee', 'bio', 'profile_photo', 'approval_status',
            'approval_status_display', 'approval_date', 'created_at'
            , 'average_rating', 'rating_count'
        ]
        read_only_fields = [
            'id', 'approval_status', 'approval_date', 'created_at'
        ]

    def get_average_rating(self, obj):
        from .models import Feedback
        from django.db.models import Avg
        data = Feedback.objects.filter(appointment__doctor=obj).aggregate(avg=Avg('rating'))
        avg = data.get('avg')
        return round(avg, 2) if avg is not None else None

    def get_rating_count(self, obj):
        from .models import Feedback
        from django.db.models import Count
        data = Feedback.objects.filter(appointment__doctor=obj).aggregate(count=Count('id'))
        return data.get('count') or 0


class DoctorProfileUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for updating doctor profile.
    """
    class Meta:
        model = DoctorProfile
        fields = [
            'hospital_name', 'hospital_address', 'city', 'state',
            'pincode', 'consultation_fee', 'bio', 'profile_photo'
        ]


class DoctorListSerializer(serializers.ModelSerializer):
    """
    Serializer for listing approved doctors.
    """
    full_name = serializers.SerializerMethodField()
    email = serializers.EmailField(source='user.email', read_only=True)
    phone = serializers.CharField(source='user.phone', read_only=True)
    average_rating = serializers.SerializerMethodField()
    rating_count = serializers.SerializerMethodField()
    
    class Meta:
        model = DoctorProfile
        fields = [
            'id', 'full_name', 'email', 'phone',
            'qualification', 'experience_years',
            'hospital_name', 'city', 'consultation_fee', 'bio', 'profile_photo'
            , 'average_rating', 'rating_count'
        ]
    
    def get_full_name(self, obj):
        return obj.user.get_full_name()

    def get_average_rating(self, obj):
        data = Feedback.objects.filter(appointment__doctor=obj).aggregate(avg=Avg('rating'))
        avg = data.get('avg')
        return round(avg, 2) if avg is not None else None

    def get_rating_count(self, obj):
        data = Feedback.objects.filter(appointment__doctor=obj).aggregate(count=Count('id'))
        return data.get('count') or 0


# ============ Availability & Time Slot Serializers ============

class DoctorAvailabilitySerializer(serializers.ModelSerializer):
    """
    Serializer for DoctorAvailability model.
    """
    day_display = serializers.CharField(
        source='get_day_of_week_display',
        read_only=True
    )
    
    class Meta:
        model = DoctorAvailability
        fields = [
            'id', 'day_of_week', 'day_display', 'start_time',
            'end_time', 'is_available'
        ]
        read_only_fields = ['id']
    
    def validate(self, attrs):
        if attrs.get('start_time') and attrs.get('end_time'):
            if attrs['start_time'] >= attrs['end_time']:
                raise serializers.ValidationError({
                    'end_time': "End time must be after start time."
                })
        return attrs


class TimeSlotSerializer(serializers.ModelSerializer):
    """
    Serializer for TimeSlot model.
    """
    doctor_name = serializers.SerializerMethodField()
    status_display = serializers.CharField(
        source='get_status_display',
        read_only=True
    )
    
    class Meta:
        model = TimeSlot
        fields = [
            'id', 'doctor', 'doctor_name', 'date', 'start_time',
            'end_time', 'status', 'status_display'
        ]
        read_only_fields = ['id', 'doctor']
    
    def get_doctor_name(self, obj):
        return obj.doctor.user.get_full_name()
    
    def validate(self, attrs):
        if attrs.get('start_time') and attrs.get('end_time'):
            if attrs['start_time'] >= attrs['end_time']:
                raise serializers.ValidationError({
                    'end_time': "End time must be after start time."
                })
        return attrs


class TimeSlotCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating time slots.
    """
    class Meta:
        model = TimeSlot
        fields = ['date', 'start_time', 'end_time']
    
    def validate(self, attrs):
        if attrs.get('start_time') and attrs.get('end_time'):
            if attrs['start_time'] >= attrs['end_time']:
                raise serializers.ValidationError({
                    'end_time': "End time must be after start time."
                })
        return attrs


# ============ Appointment Serializers ============

class AppointmentSerializer(serializers.ModelSerializer):
    """
    Serializer for Appointment model with flat structure.
    Returns patient info, date, and time at the top level.
    """
    patient = serializers.SerializerMethodField()
    patient_name = serializers.SerializerMethodField()
    doctor_name = serializers.SerializerMethodField()
    doctor_specialization = serializers.CharField(source='doctor.get_specialization_display', read_only=True)
    date = serializers.SerializerMethodField()
    start_time = serializers.SerializerMethodField()
    end_time = serializers.SerializerMethodField()
    status_display = serializers.CharField(
        source='get_status_display',
        read_only=True
    )
    feedback = serializers.SerializerMethodField()
    
    class Meta:
        model = Appointment
        fields = [
            'id', 'patient', 'patient_name', 'doctor', 'doctor_name', 'doctor_specialization',
            'date', 'start_time', 'end_time', 'time_slot',
            'status', 'status_display', 'reason', 'notes', 
            'cancellation_reason', 'booked_at', 'feedback'
        ]
        read_only_fields = ['id', 'booked_at']
    
    def get_patient(self, obj):
        """Return patient user ID"""
        return obj.user.id
    
    def get_patient_name(self, obj):
        """Return patient full name"""
        return obj.user.get_full_name()
    
    def get_doctor_name(self, obj):
        """Return doctor full name"""
        return obj.doctor.user.get_full_name()
    
    def get_date(self, obj):
        """Return appointment date from time slot"""
        return obj.time_slot.date.strftime('%Y-%m-%d')
    
    def get_start_time(self, obj):
        """Return appointment start time from time slot"""
        return obj.time_slot.start_time.strftime('%H:%M')
    
    def get_end_time(self, obj):
        """Return appointment end time from time slot"""
        return obj.time_slot.end_time.strftime('%H:%M')

    def get_feedback(self, obj):
        """Return feedback data if exists"""
        if hasattr(obj, 'feedback'):
            return {
                'rating': obj.feedback.rating,
                'comment': obj.feedback.comment,
                'created_at': obj.feedback.created_at
            }
        return None


class AppointmentCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating appointments.
    """
    class Meta:
        model = Appointment
        fields = ['doctor', 'time_slot', 'reason', 'notes']
    
    def validate_time_slot(self, value):
        if value.status != 'AVAILABLE':
            raise serializers.ValidationError(
                "This time slot is not available."
            )
        return value
    
    def validate(self, attrs):
        # Ensure time slot belongs to the selected doctor
        if attrs['time_slot'].doctor != attrs['doctor']:
            raise serializers.ValidationError({
                'time_slot': "Time slot doesn't belong to the selected doctor."
            })
        return attrs


class AppointmentUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for updating appointment status.
    """
    class Meta:
        model = Appointment
        fields = ['status', 'notes', 'cancellation_reason']


# ============ Feedback Serializers ============

class FeedbackSerializer(serializers.ModelSerializer):
    """
    Serializer for Feedback model.
    """
    user_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Feedback
        fields = [
            'id', 'appointment', 'user_name', 'rating',
            'comment', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_user_name(self, obj):
        return obj.appointment.user.get_full_name()


class FeedbackCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating feedback.
    """
    class Meta:
        model = Feedback
        fields = ['appointment', 'rating', 'comment']
    
    def validate_appointment(self, value):
        if value.status != 'COMPLETED':
            raise serializers.ValidationError(
                "Feedback can only be submitted for completed appointments."
            )
        
        # Check if feedback already exists
        if hasattr(value, 'feedback'):
            raise serializers.ValidationError(
                "Feedback already submitted for this appointment."
            )
        
        return value


# ============ Diabetes Prediction Serializers ============


# ============ Diabetes Prediction Serializers ============

class DiabetesPredictionInputSerializer(serializers.Serializer):
    """
    Serializer for diabetes prediction input parameters.
    """
    pregnancies = serializers.IntegerField(
        min_value=0,
        required=True,
        help_text="Number of pregnancies"
    )
    glucose = serializers.FloatField(
        min_value=0,
        required=True,
        help_text="Glucose level in mg/dL"
    )
    blood_pressure = serializers.FloatField(
        min_value=0,
        required=True,
        help_text="Blood pressure in mm Hg"
    )
    skin_thickness = serializers.FloatField(
        min_value=0,
        required=True,
        help_text="Skin thickness in mm"
    )
    insulin = serializers.FloatField(
        min_value=0,
        required=True,
        help_text="Insulin level in mu U/ml"
    )
    bmi = serializers.FloatField(
        min_value=0,
        required=True,
        help_text="Body Mass Index"
    )
    diabetes_pedigree_function = serializers.FloatField(
        min_value=0,
        required=True,
        help_text="Diabetes pedigree function value"
    )
    age = serializers.IntegerField(
        min_value=1,
        required=True,
        help_text="Age in years"
    )


class DiabetesPredictionSerializer(serializers.ModelSerializer):
    """
    Serializer for DiabetesPrediction model.
    """
    prediction_label = serializers.ReadOnlyField()
    risk_level_display = serializers.CharField(
        source='get_risk_level_display',
        read_only=True
    )
    
    class Meta:
        model = DiabetesPrediction
        fields = [
            'id', 'pregnancies', 'glucose', 'blood_pressure',
            'skin_thickness', 'insulin', 'bmi',
            'diabetes_pedigree_function', 'age', 'prediction_result',
            'prediction_label', 'probability_score', 'risk_level',
            'risk_level_display', 'created_at'
        ]
        read_only_fields = [
            'id', 'prediction_result', 'probability_score',
            'risk_level', 'created_at'
        ]


# ============ XGBoost Prediction Serializers ============

class XGBoostPredictionInputSerializer(serializers.Serializer):
    """
    Serializer for XGBoost diabetes prediction input parameters.
    """
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ]
    
    SMOKING_CHOICES = [
        ('never', 'Never'),
        ('former', 'Former'),
        ('current', 'Current'),
        ('ever', 'Ever'),
        ('not current', 'Not Current'),
        ('No Info', 'No Info'),
    ]
    
    gender = serializers.ChoiceField(
        choices=GENDER_CHOICES,
        required=True,
        help_text="Gender (Male/Female/Other)"
    )
    age = serializers.FloatField(
        min_value=0,
        max_value=120,
        required=True,
        help_text="Age in years"
    )
    hypertension = serializers.IntegerField(
        min_value=0,
        max_value=1,
        required=True,
        help_text="Hypertension status (0=No, 1=Yes)"
    )
    heart_disease = serializers.IntegerField(
        min_value=0,
        max_value=1,
        required=True,
        help_text="Heart disease status (0=No, 1=Yes)"
    )
    smoking_history = serializers.ChoiceField(
        choices=SMOKING_CHOICES,
        required=True,
        help_text="Smoking history"
    )
    bmi = serializers.FloatField(
        min_value=0,
        max_value=100,
        required=True,
        help_text="Body Mass Index"
    )
    hba1c_level = serializers.FloatField(
        min_value=0,
        max_value=20,
        required=True,
        help_text="HbA1c level"
    )
    blood_glucose_level = serializers.FloatField(
        min_value=0,
        max_value=500,
        required=True,
        help_text="Blood glucose level"
    )


class XGBoostPredictionSerializer(serializers.ModelSerializer):
    """
    Serializer for XGBoostPrediction model.
    """
    prediction_label = serializers.ReadOnlyField()
    risk_level_display = serializers.CharField(
        source='get_risk_level_display',
        read_only=True
    )
    
    class Meta:
        model = XGBoostPrediction
        fields = [
            'id', 'gender', 'age', 'hypertension', 'heart_disease',
            'smoking_history', 'bmi', 'hba1c_level', 'blood_glucose_level',
            'prediction_result', 'prediction_label', 'probability_score',
            'risk_level', 'risk_level_display', 'created_at'
        ]
        read_only_fields = [
            'id', 'prediction_result', 'probability_score',
            'risk_level', 'created_at'
        ]

class BloodReportOCRSerializer(serializers.Serializer):
    """
    Serializer for blood report OCR.
    """
    report_image = serializers.ImageField(required=True)

class OCRResultSerializer(serializers.Serializer):
    """
    Serializer for OCR extraction results.
    """
    success = serializers.BooleanField()
    extracted_text = serializers.CharField(required=False)
    values = serializers.JSONField()
    error = serializers.CharField(required=False)
