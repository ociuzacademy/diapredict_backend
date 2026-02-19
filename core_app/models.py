"""
Core App Models for DiaPredict Platform

This module contains all the core models for users, doctors,
appointments, feedback, and diabetes predictions.
"""
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.core.validators import MinValueValidator, MaxValueValidator
from .managers import CustomUserManager


class CustomUser(AbstractBaseUser, PermissionsMixin):
    """
    Custom User model with role-based access control.
    
    Roles:
        - ADMIN: Platform administrators
        - DOCTOR: Healthcare professionals
        - USER: Regular platform users
    """
    
    ROLE_CHOICES = [
        ('ADMIN', 'Admin'),
        ('DOCTOR', 'Doctor'),
        ('USER', 'User'),
    ]
    
    email = models.EmailField(
        unique=True,
        verbose_name='Email Address',
        help_text='Primary email for authentication'
    )
    first_name = models.CharField(max_length=100, verbose_name='First Name')
    last_name = models.CharField(max_length=100, verbose_name='Last Name')
    phone = models.CharField(max_length=15, blank=True, verbose_name='Phone Number')
    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='USER',
        verbose_name='User Role'
    )
    
    # Status fields
    is_active = models.BooleanField(default=True, verbose_name='Active Status')
    is_staff = models.BooleanField(default=False, verbose_name='Staff Status')
    
    # Timestamps
    date_joined = models.DateTimeField(auto_now_add=True, verbose_name='Date Joined')
    last_updated = models.DateTimeField(auto_now=True, verbose_name='Last Updated')
    
    objects = CustomUserManager()
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']
    
    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-date_joined']
    
    def __str__(self):
        return f"{self.email} ({self.role})"
    
    def get_full_name(self):
        """Return the full name of the user."""
        return f"{self.first_name} {self.last_name}"
    
    def get_short_name(self):
        """Return the first name of the user."""
        return self.first_name
    
    @property
    def is_admin(self):
        """Check if user is an admin."""
        return self.role == 'ADMIN'
    
    @property
    def is_doctor(self):
        """Check if user is a doctor."""
        return self.role == 'DOCTOR'
    
    @property
    def is_regular_user(self):
        """Check if user is a regular user."""
        return self.role == 'USER'


class UserProfile(models.Model):
    """
    Extended profile for regular users.
    Contains additional health and personal information.
    """
    
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]
    
    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='user_profile',
        limit_choices_to={'role': 'USER'}
    )
    date_of_birth = models.DateField(null=True, blank=True, verbose_name='Date of Birth')
    gender = models.CharField(
        max_length=1,
        choices=GENDER_CHOICES,
        blank=True,
        verbose_name='Gender'
    )
    address = models.TextField(blank=True, verbose_name='Address')
    city = models.CharField(max_length=100, blank=True, verbose_name='City')
    state = models.CharField(max_length=100, blank=True, verbose_name='State')
    pincode = models.CharField(max_length=10, blank=True, verbose_name='Pincode')
    emergency_contact = models.CharField(
        max_length=15,
        blank=True,
        verbose_name='Emergency Contact'
    )
    blood_group = models.CharField(max_length=5, blank=True, verbose_name='Blood Group')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'
    
    def __str__(self):
        return f"Profile: {self.user.get_full_name()}"


class DoctorProfile(models.Model):
    """
    Profile for doctors with approval status and professional details.
    Doctors are inactive until approved by admin.
    """
    
    APPROVAL_STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]
    
    SPECIALIZATION_CHOICES = [
        ('DIABETOLOGIST', 'Diabetologist'),
    ]
    
    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='doctor_profile',
        limit_choices_to={'role': 'DOCTOR'}
    )
    specialization = models.CharField(
        max_length=50,
        choices=SPECIALIZATION_CHOICES,
        default='DIABETOLOGIST',
        verbose_name='Specialization'
    )
    qualification = models.CharField(max_length=200, verbose_name='Qualification')
    experience_years = models.PositiveIntegerField(
        default=0,
        verbose_name='Years of Experience'
    )
    license_number = models.CharField(
        max_length=50,
        unique=True,
        verbose_name='Medical License Number'
    )
    hospital_name = models.CharField(max_length=200, blank=True, verbose_name='Hospital/Clinic Name')
    hospital_address = models.TextField(blank=True, verbose_name='Hospital Address')
    city = models.CharField(max_length=100, verbose_name='City')
    state = models.CharField(max_length=100, blank=True, verbose_name='State')
    pincode = models.CharField(max_length=10, blank=True, verbose_name='Pincode')
    consultation_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        verbose_name='Consultation Fee'
    )
    bio = models.TextField(blank=True, verbose_name='About Doctor')
    profile_photo = models.ImageField(
        upload_to='doctor_photos/',
        null=True,
        blank=True,
        verbose_name='Profile Photo'
    )
    
    # Approval status
    approval_status = models.CharField(
        max_length=10,
        choices=APPROVAL_STATUS_CHOICES,
        default='PENDING',
        verbose_name='Approval Status'
    )
    approval_date = models.DateTimeField(null=True, blank=True, verbose_name='Approval Date')
    rejection_reason = models.TextField(blank=True, verbose_name='Rejection Reason')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Doctor Profile'
        verbose_name_plural = 'Doctor Profiles'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Dr. {self.user.get_full_name()} - {self.specialization}"
    
    @property
    def is_approved(self):
        """Check if doctor is approved."""
        return self.approval_status == 'APPROVED'


class DoctorAvailability(models.Model):
    """
    Doctor's availability for appointments.
    Defines which days a doctor is available.
    """
    
    DAY_CHOICES = [
        (0, 'Monday'),
        (1, 'Tuesday'),
        (2, 'Wednesday'),
        (3, 'Thursday'),
        (4, 'Friday'),
        (5, 'Saturday'),
        (6, 'Sunday'),
    ]
    
    doctor = models.ForeignKey(
        DoctorProfile,
        on_delete=models.CASCADE,
        related_name='availabilities'
    )
    day_of_week = models.IntegerField(
        choices=DAY_CHOICES,
        verbose_name='Day of Week'
    )
    start_time = models.TimeField(verbose_name='Start Time')
    end_time = models.TimeField(verbose_name='End Time')
    is_available = models.BooleanField(default=True, verbose_name='Available')
    
    class Meta:
        verbose_name = 'Doctor Availability'
        verbose_name_plural = 'Doctor Availabilities'
        unique_together = ['doctor', 'day_of_week']
        ordering = ['day_of_week', 'start_time']
    
    def __str__(self):
        return f"{self.doctor.user.get_full_name()} - {self.get_day_of_week_display()}"


class TimeSlot(models.Model):
    """
    Specific time slots for appointments.
    Created based on doctor's availability.
    """
    
    STATUS_CHOICES = [
        ('AVAILABLE', 'Available'),
        ('BOOKED', 'Booked'),
        ('BLOCKED', 'Blocked'),
    ]
    
    doctor = models.ForeignKey(
        DoctorProfile,
        on_delete=models.CASCADE,
        related_name='time_slots'
    )
    date = models.DateField(verbose_name='Date')
    start_time = models.TimeField(verbose_name='Start Time')
    end_time = models.TimeField(verbose_name='End Time')
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='AVAILABLE',
        verbose_name='Status'
    )
    
    class Meta:
        verbose_name = 'Time Slot'
        verbose_name_plural = 'Time Slots'
        unique_together = ['doctor', 'date', 'start_time']
        ordering = ['date', 'start_time']
    
    def __str__(self):
        return f"{self.doctor.user.get_full_name()} - {self.date} {self.start_time}"
    
    @property
    def is_available(self):
        """Check if slot is available for booking."""
        return self.status == 'AVAILABLE'


class Appointment(models.Model):
    """
    Appointment bookings between users and doctors.
    """
    
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('CONFIRMED', 'Confirmed'),
        ('CANCELLED', 'Cancelled'),
        ('COMPLETED', 'Completed'),
        ('NO_SHOW', 'No Show'),
    ]
    
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='appointments',
        limit_choices_to={'role': 'USER'}
    )
    doctor = models.ForeignKey(
        DoctorProfile,
        on_delete=models.CASCADE,
        related_name='appointments'
    )
    time_slot = models.OneToOneField(
        TimeSlot,
        on_delete=models.CASCADE,
        related_name='appointment'
    )
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='PENDING',
        verbose_name='Status'
    )
    reason = models.TextField(blank=True, verbose_name='Reason for Visit')
    notes = models.TextField(blank=True, verbose_name='Additional Notes')
    cancellation_reason = models.TextField(blank=True, verbose_name='Cancellation Reason')
    
    # Timestamps
    booked_at = models.DateTimeField(auto_now_add=True, verbose_name='Booked At')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Updated At')
    
    class Meta:
        verbose_name = 'Appointment'
        verbose_name_plural = 'Appointments'
        ordering = ['-booked_at']
    
    def __str__(self):
        return f"{self.user.get_full_name()} with Dr. {self.doctor.user.get_full_name()} on {self.time_slot.date}"


class Feedback(models.Model):
    """
    User feedback for completed appointments.
    """
    
    appointment = models.OneToOneField(
        Appointment,
        on_delete=models.CASCADE,
        related_name='feedback'
    )
    rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name='Rating (1-5)'
    )
    comment = models.TextField(blank=True, verbose_name='Comment')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Feedback'
        verbose_name_plural = 'Feedbacks'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Feedback for {self.appointment} - Rating: {self.rating}"


    def __str__(self):
        return f"Feedback for {self.appointment} - Rating: {self.rating}"


class DiabetesPrediction(models.Model):

    """
    Stores diabetes prediction results for users.
    Contains input health parameters and prediction output.
    """
    
    RISK_LEVEL_CHOICES = [
        ('LOW', 'Low Risk'),
        ('MEDIUM', 'Medium Risk'),
        ('HIGH', 'High Risk'),
    ]
    
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='predictions',
        limit_choices_to={'role': 'USER'}
    )
    
    # Input Parameters
    pregnancies = models.PositiveIntegerField(
        default=0,
        verbose_name='Number of Pregnancies'
    )
    glucose = models.FloatField(
        validators=[MinValueValidator(0)],
        verbose_name='Glucose Level (mg/dL)'
    )
    blood_pressure = models.FloatField(
        validators=[MinValueValidator(0)],
        verbose_name='Blood Pressure (mm Hg)'
    )
    skin_thickness = models.FloatField(
        validators=[MinValueValidator(0)],
        verbose_name='Skin Thickness (mm)'
    )
    insulin = models.FloatField(
        validators=[MinValueValidator(0)],
        verbose_name='Insulin Level (mu U/ml)'
    )
    bmi = models.FloatField(
        validators=[MinValueValidator(0)],
        verbose_name='BMI'
    )
    diabetes_pedigree_function = models.FloatField(
        validators=[MinValueValidator(0)],
        verbose_name='Diabetes Pedigree Function'
    )
    age = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        verbose_name='Age'
    )
    
    # Prediction Output
    prediction_result = models.BooleanField(
        verbose_name='Diabetic Prediction',
        help_text='True = Diabetic, False = Non-Diabetic'
    )
    probability_score = models.FloatField(
        validators=[MinValueValidator(0), MaxValueValidator(1)],
        verbose_name='Probability Score'
    )
    risk_level = models.CharField(
        max_length=10,
        choices=RISK_LEVEL_CHOICES,
        verbose_name='Risk Level'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Prediction Date')
    
    class Meta:
        verbose_name = 'Diabetes Prediction'
        verbose_name_plural = 'Diabetes Predictions'
        ordering = ['-created_at']
    
    def __str__(self):
        result = "Diabetic" if self.prediction_result else "Non-Diabetic"
        return f"{self.user.get_full_name()} - {result} ({self.created_at.date()})"
    
    @property
    def prediction_label(self):
        """Return human-readable prediction label."""
        return "Diabetic" if self.prediction_result else "Non-Diabetic"


class XGBoostPrediction(models.Model):
    """
    Stores diabetes prediction results using XGBoost model.
    Contains input health parameters specific to the XGBoost model.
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
    
    RISK_LEVEL_CHOICES = [
        ('LOW', 'Low Risk'),
        ('MEDIUM', 'Medium Risk'),
        ('HIGH', 'High Risk'),
    ]
    
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='xgboost_predictions',
        limit_choices_to={'role': 'USER'}
    )
    
    # Input Parameters
    gender = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES,
        verbose_name='Gender'
    )
    age = models.FloatField(
        validators=[MinValueValidator(0)],
        verbose_name='Age'
    )
    hypertension = models.BooleanField(
        default=False,
        verbose_name='Hypertension'
    )
    heart_disease = models.BooleanField(
        default=False,
        verbose_name='Heart Disease'
    )
    smoking_history = models.CharField(
        max_length=20,
        choices=SMOKING_CHOICES,
        verbose_name='Smoking History'
    )
    bmi = models.FloatField(
        validators=[MinValueValidator(0)],
        verbose_name='BMI'
    )
    hba1c_level = models.FloatField(
        validators=[MinValueValidator(0)],
        verbose_name='HbA1c Level'
    )
    blood_glucose_level = models.FloatField(
        validators=[MinValueValidator(0)],
        verbose_name='Blood Glucose Level'
    )
    
    # Prediction Output
    prediction_result = models.BooleanField(
        verbose_name='Diabetic Prediction',
        help_text='True = Diabetic, False = Non-Diabetic'
    )
    probability_score = models.FloatField(
        validators=[MinValueValidator(0), MaxValueValidator(1)],
        verbose_name='Probability Score'
    )
    risk_level = models.CharField(
        max_length=10,
        choices=RISK_LEVEL_CHOICES,
        verbose_name='Risk Level'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Prediction Date')
    
    class Meta:
        verbose_name = 'XGBoost Prediction'
        verbose_name_plural = 'XGBoost Predictions'
        ordering = ['-created_at']
    
    def __str__(self):
        result = "Diabetic" if self.prediction_result else "Non-Diabetic"
        return f"{self.user.get_full_name()} - {result} ({self.created_at.date()})"
    
    @property
    def prediction_label(self):
        """Return human-readable prediction label."""
        return "Diabetic" if self.prediction_result else "Non-Diabetic"

