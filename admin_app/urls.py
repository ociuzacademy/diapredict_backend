"""
Admin App URL Configuration

Routes for admin APIs and template-based dashboard.
"""
from django.urls import path

from .views import (
    # API Views
    AdminLoginView, AdminDashboardView,
    AdminUserListView, AdminUserDetailView,
    PendingDoctorsView, ApprovedDoctorsView, RejectedDoctorsView,
    DoctorApprovalView, ApproveDoctorView, RejectDoctorView,
    AdminAppointmentListView,
    # Template Views
    admin_login_page, admin_dashboard_page, admin_users_page,
    admin_pending_doctors_page, admin_approved_doctors_page,
    admin_rejected_doctors_page, admin_bookings_page,
    approve_doctor_action, reject_doctor_action, toggle_user_status,
    admin_logout
)

# Remove app_name to avoid namespace issues with template URL lookups

urlpatterns = [
    # ============ API Endpoints ============
    # Admin Authentication
    path('login/', AdminLoginView.as_view(), name='admin-login'),
    
    # Dashboard API
    path('api/dashboard/', AdminDashboardView.as_view(), name='admin-dashboard-api'),
    
    # User Management API
    path('api/users/', AdminUserListView.as_view(), name='admin-users-api'),
    path('api/users/<int:user_id>/', AdminUserDetailView.as_view(), name='admin-user-detail-api'),
    
    # Doctor Management API
    path('api/doctors/pending/', PendingDoctorsView.as_view(), name='pending-doctors-api'),
    path('api/doctors/approved/', ApprovedDoctorsView.as_view(), name='approved-doctors-api'),
    path('api/doctors/rejected/', RejectedDoctorsView.as_view(), name='rejected-doctors-api'),
    path('api/doctors/<int:doctor_id>/', DoctorApprovalView.as_view(), name='doctor-approval-api'),
    path('api/doctors/<int:doctor_id>/approve/', ApproveDoctorView.as_view(), name='approve-doctor-api'),
    path('api/doctors/<int:doctor_id>/reject/', RejectDoctorView.as_view(), name='reject-doctor-api'),
    
    # Appointment Management API
    path('api/appointments/', AdminAppointmentListView.as_view(), name='admin-appointments-api'),
    
    # ============ Template-Based Dashboard ============
    # Login/Logout
    path('dashboard/login/', admin_login_page, name='admin_login_page'),
    path('dashboard/logout/', admin_logout, name='admin_logout'),
    
    # Dashboard Home
    path('dashboard/', admin_dashboard_page, name='admin_dashboard_page'),
    
    # User Management
    path('dashboard/users/', admin_users_page, name='admin_users_page'),
    path('dashboard/users/<int:user_id>/toggle/', toggle_user_status, name='toggle_user_status'),
    
    # Doctor Management
    path('dashboard/doctors/pending/', admin_pending_doctors_page, name='admin_pending_doctors_page'),
    path('dashboard/doctors/approved/', admin_approved_doctors_page, name='admin_approved_doctors_page'),
    path('dashboard/doctors/rejected/', admin_rejected_doctors_page, name='admin_rejected_doctors_page'),
    path('dashboard/doctors/<int:doctor_id>/approve/', approve_doctor_action, name='approve_doctor_action'),
    path('dashboard/doctors/<int:doctor_id>/reject/', reject_doctor_action, name='reject_doctor_action'),
    
    # Bookings
    path('dashboard/bookings/', admin_bookings_page, name='admin_bookings_page'),
]
