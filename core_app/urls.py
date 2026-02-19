"""
Core App URL Configuration

Routes for user and doctor APIs.
"""
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    # Authentication
    UserRegistrationView, DoctorRegistrationView, LoginView,
    
    # User APIs
    UserProfileView, ApprovedDoctorListView, DoctorTimeSlotsView,
    UserAppointmentView, UserAppointmentDetailView, UserFeedbackView, MedicalHistoryView,
    DiabetesPredictionView, HealthParametersView, XGBoostPredictionView, BloodReportOCRView,
    
    # Doctor APIs
    DoctorProfileView, DoctorAvailabilityView, DoctorTimeSlotsManageView,
    DoctorAppointmentView, DoctorAppointmentUpdateView, DoctorFeedbackView,
    DoctorRatingsView, DoctorFeedbacksListView, TopRatedDoctorsView,
)

app_name = 'core_app'

urlpatterns = [
    # ============ Authentication URLs ============
    path('auth/register/', UserRegistrationView.as_view(), name='user-register'),
    path('auth/register/doctor/', DoctorRegistrationView.as_view(), name='doctor-register'),
    path('auth/login/', LoginView.as_view(), name='login'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    
    # ============ User URLs ============
    path('user/profile/', UserProfileView.as_view(), name='user-profile'),
    path('user/doctors/', ApprovedDoctorListView.as_view(), name='approved-doctors'),
    path('user/doctors/<int:doctor_id>/slots/', DoctorTimeSlotsView.as_view(), name='doctor-slots'),
    path('user/appointments/', UserAppointmentView.as_view(), name='user-appointments'),
    path('user/appointments/<int:appointment_id>/', UserAppointmentDetailView.as_view(), name='user-appointment-detail'),
    path('user/feedback/', UserFeedbackView.as_view(), name='user-feedback'),
    path('user/medical-history/', MedicalHistoryView.as_view(), name='medical-history'),
   
    path('user/health-params/', HealthParametersView.as_view(), name='health-params'),
    path('user/predict/', DiabetesPredictionView.as_view(), name='predict'),
    path('user/predict/xgboost/', XGBoostPredictionView.as_view(), name='predict-xgboost'),
    path('user/ocr/report/', BloodReportOCRView.as_view(), name='report-ocr'),
    
    # ============ Doctor URLs ============
    path('doctor/profile/', DoctorProfileView.as_view(), name='doctor-profile'),
    path('doctor/availability/', DoctorAvailabilityView.as_view(), name='doctor-availability'),
    path('doctor/timeslots/', DoctorTimeSlotsManageView.as_view(), name='doctor-timeslots'),
    path('doctor/timeslots/<int:slot_id>/', DoctorTimeSlotsManageView.as_view(), name='doctor-timeslot-detail'),
    path('doctor/appointments/', DoctorAppointmentView.as_view(), name='doctor-appointments'),
    path('doctor/appointments/<int:appointment_id>/', DoctorAppointmentUpdateView.as_view(), name='doctor-appointment-update'),
    path('doctor/feedback/', DoctorFeedbackView.as_view(), name='doctor-feedback'),
    path('doctor/<int:doctor_id>/ratings/', DoctorRatingsView.as_view(), name='doctor-ratings'),
    path('doctor/<int:doctor_id>/feedbacks/', DoctorFeedbacksListView.as_view(), name='doctor-feedbacks-list'),
    path('doctors/top-rated/', TopRatedDoctorsView.as_view(), name='top-rated-doctors'),
]
