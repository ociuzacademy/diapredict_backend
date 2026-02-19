"""
Admin App Views for DiaPredict Platform

API views for platform administration including
user management, doctor approvals, and system oversight.
"""
from rest_framework import status, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.utils import timezone
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from core_app.models import (
    CustomUser, DoctorProfile, Appointment, DiabetesPrediction
)
from core_app.serializers import LoginSerializer, UserSerializer
from core_app.permissions import IsAdminUser
from .serializers import (
    AdminUserListSerializer, DoctorApprovalSerializer,
    PendingDoctorSerializer, ApprovedDoctorSerializer,
    RejectedDoctorSerializer, AdminAppointmentSerializer,
    DashboardStatsSerializer
)


def get_tokens_for_user(user):
    """
    Generate JWT tokens for a user.
    """
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }


# ============ Admin Authentication ============

class AdminLoginView(APIView):
    """
    API endpoint for admin login.
    Only users with ADMIN role can login through this endpoint.
    """
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="Admin login with email and password",
        request_body=LoginSerializer,
        responses={
            200: openapi.Response(
                description="Login successful",
                examples={
                    "application/json": {
                        "success": True,
                        "message": "Admin login successful",
                        "data": {
                            "user": {"id": 1, "email": "admin@example.com", "role": "ADMIN"},
                            "tokens": {"access": "...", "refresh": "..."}
                        }
                    }
                }
            ),
            401: "Invalid credentials",
            403: "Not an admin user"
        },
        tags=['Admin']
    )
    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            # Check if user is admin
            if user.role != 'ADMIN':
                return Response({
                    'success': False,
                    'message': 'Access denied. Admin privileges required.'
                }, status=status.HTTP_403_FORBIDDEN)
            
            tokens = get_tokens_for_user(user)
            
            return Response({
                'success': True,
                'message': 'Admin login successful',
                'data': {
                    'user': UserSerializer(user).data,
                    'tokens': tokens
                }
            }, status=status.HTTP_200_OK)
        
        return Response({
            'success': False,
            'message': 'Login failed',
            'errors': serializer.errors
        }, status=status.HTTP_401_UNAUTHORIZED)


# ============ Dashboard ============

class AdminDashboardView(APIView):
    """
    API endpoint for admin dashboard statistics.
    """
    permission_classes = [IsAdminUser]
    
    @swagger_auto_schema(
        operation_description="Get admin dashboard statistics",
        responses={200: DashboardStatsSerializer},
        tags=['Admin']
    )
    def get(self, request):
        stats = {
            'total_users': CustomUser.objects.filter(role='USER').count(),
            'total_doctors': CustomUser.objects.filter(role='DOCTOR').count(),
            'pending_doctors': DoctorProfile.objects.filter(approval_status='PENDING').count(),
            'approved_doctors': DoctorProfile.objects.filter(approval_status='APPROVED').count(),
            'rejected_doctors': DoctorProfile.objects.filter(approval_status='REJECTED').count(),
            'total_appointments': Appointment.objects.count(),
            'pending_appointments': Appointment.objects.filter(status='PENDING').count(),
            'completed_appointments': Appointment.objects.filter(status='COMPLETED').count(),
            'total_predictions': DiabetesPrediction.objects.count(),
        }
        
        serializer = DashboardStatsSerializer(stats)
        return Response({
            'success': True,
            'data': serializer.data
        })


# ============ User Management ============

class AdminUserListView(generics.ListAPIView):
    """
    API endpoint for listing all users.
    """
    permission_classes = [IsAdminUser]
    serializer_class = AdminUserListSerializer
    
    @swagger_auto_schema(
        operation_description="List all users (excluding admins)",
        manual_parameters=[
            openapi.Parameter(
                'role', openapi.IN_QUERY,
                description="Filter by role (USER, DOCTOR)",
                type=openapi.TYPE_STRING
            ),
            openapi.Parameter(
                'is_active', openapi.IN_QUERY,
                description="Filter by active status",
                type=openapi.TYPE_BOOLEAN
            ),
        ],
        tags=['Admin']
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    def get_queryset(self):
        queryset = CustomUser.objects.exclude(role='ADMIN')
        
        # Filter by role
        role = self.request.query_params.get('role')
        if role:
            queryset = queryset.filter(role=role)
        
        # Filter by active status
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            is_active_bool = is_active.lower() == 'true'
            queryset = queryset.filter(is_active=is_active_bool)
        
        return queryset.order_by('-date_joined')


class AdminUserDetailView(APIView):
    """
    API endpoint for viewing individual user details.
    """
    permission_classes = [IsAdminUser]
    
    @swagger_auto_schema(
        operation_description="Get user details",
        responses={200: AdminUserListSerializer},
        tags=['Admin']
    )
    def get(self, request, user_id):
        try:
            user = CustomUser.objects.get(id=user_id)
        except CustomUser.DoesNotExist:
            return Response({
                'success': False,
                'message': 'User not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = AdminUserListSerializer(user)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    @swagger_auto_schema(
        operation_description="Toggle user active status",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'is_active': openapi.Schema(type=openapi.TYPE_BOOLEAN)
            }
        ),
        responses={200: AdminUserListSerializer},
        tags=['Admin']
    )
    def patch(self, request, user_id):
        try:
            user = CustomUser.objects.get(id=user_id)
        except CustomUser.DoesNotExist:
            return Response({
                'success': False,
                'message': 'User not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Don't allow deactivating admins
        if user.role == 'ADMIN':
            return Response({
                'success': False,
                'message': 'Cannot modify admin users'
            }, status=status.HTTP_403_FORBIDDEN)
        
        is_active = request.data.get('is_active')
        if is_active is not None:
            user.is_active = is_active
            user.save()
        
        return Response({
            'success': True,
            'message': 'User updated successfully',
            'data': AdminUserListSerializer(user).data
        })


# ============ Doctor Management ============

class PendingDoctorsView(generics.ListAPIView):
    """
    API endpoint for listing pending doctor registrations.
    """
    permission_classes = [IsAdminUser]
    serializer_class = PendingDoctorSerializer
    
    @swagger_auto_schema(
        operation_description="List all pending doctor registrations",
        tags=['Admin']
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    def get_queryset(self):
        return DoctorProfile.objects.filter(
            approval_status='PENDING'
        ).order_by('-created_at')


class ApprovedDoctorsView(generics.ListAPIView):
    """
    API endpoint for listing approved doctors.
    """
    permission_classes = [IsAdminUser]
    serializer_class = ApprovedDoctorSerializer
    
    @swagger_auto_schema(
        operation_description="List all approved doctors",
        tags=['Admin']
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    def get_queryset(self):
        return DoctorProfile.objects.filter(
            approval_status='APPROVED'
        ).order_by('-approval_date')


class RejectedDoctorsView(generics.ListAPIView):
    """
    API endpoint for listing rejected doctors.
    """
    permission_classes = [IsAdminUser]
    serializer_class = RejectedDoctorSerializer
    
    @swagger_auto_schema(
        operation_description="List all rejected doctors",
        tags=['Admin']
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    def get_queryset(self):
        return DoctorProfile.objects.filter(
            approval_status='REJECTED'
        ).order_by('-created_at')


class DoctorApprovalView(APIView):
    """
    API endpoint for approving or rejecting a doctor.
    """
    permission_classes = [IsAdminUser]
    
    @swagger_auto_schema(
        operation_description="Get doctor details for approval",
        responses={200: PendingDoctorSerializer},
        tags=['Admin']
    )
    def get(self, request, doctor_id):
        try:
            doctor = DoctorProfile.objects.get(id=doctor_id)
        except DoctorProfile.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Doctor not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = PendingDoctorSerializer(doctor)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    @swagger_auto_schema(
        operation_description="Approve or reject a doctor",
        request_body=DoctorApprovalSerializer,
        responses={
            200: openapi.Response(
                description="Action completed",
                examples={
                    "application/json": {
                        "success": True,
                        "message": "Doctor approved successfully"
                    }
                }
            )
        },
        tags=['Admin']
    )
    def post(self, request, doctor_id):
        try:
            doctor = DoctorProfile.objects.get(id=doctor_id)
        except DoctorProfile.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Doctor not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = DoctorApprovalSerializer(data=request.data)
        if serializer.is_valid():
            action = serializer.validated_data['action']
            
            if action == 'approve':
                doctor.approval_status = 'APPROVED'
                doctor.approval_date = timezone.now()
                doctor.save()
                
                # Activate doctor's user account
                doctor.user.is_active = True
                doctor.user.save()
                
                return Response({
                    'success': True,
                    'message': f'Dr. {doctor.user.get_full_name()} approved successfully',
                    'data': ApprovedDoctorSerializer(doctor).data
                })
            
            else:  # reject
                doctor.approval_status = 'REJECTED'
                doctor.rejection_reason = serializer.validated_data.get('rejection_reason', '')
                doctor.save()
                
                return Response({
                    'success': True,
                    'message': f'Dr. {doctor.user.get_full_name()} rejected',
                    'data': RejectedDoctorSerializer(doctor).data
                })
        
        return Response({
            'success': False,
            'message': 'Invalid data',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


class ApproveDoctorView(APIView):
    """
    API endpoint for approving a doctor (simplified).
    """
    permission_classes = [IsAdminUser]
    
    @swagger_auto_schema(
        operation_description="Approve a doctor registration",
        responses={200: ApprovedDoctorSerializer},
        tags=['Admin']
    )
    def post(self, request, doctor_id):
        try:
            doctor = DoctorProfile.objects.get(id=doctor_id)
        except DoctorProfile.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Doctor not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        if doctor.approval_status == 'APPROVED':
            return Response({
                'success': False,
                'message': 'Doctor is already approved'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        doctor.approval_status = 'APPROVED'
        doctor.approval_date = timezone.now()
        doctor.save()
        
        # Activate doctor's user account
        doctor.user.is_active = True
        doctor.user.save()
        
        return Response({
            'success': True,
            'message': f'Dr. {doctor.user.get_full_name()} approved successfully',
            'data': ApprovedDoctorSerializer(doctor).data
        })


class RejectDoctorView(APIView):
    """
    API endpoint for rejecting a doctor.
    """
    permission_classes = [IsAdminUser]
    
    @swagger_auto_schema(
        operation_description="Reject a doctor registration",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['rejection_reason'],
            properties={
                'rejection_reason': openapi.Schema(type=openapi.TYPE_STRING)
            }
        ),
        responses={200: RejectedDoctorSerializer},
        tags=['Admin']
    )
    def post(self, request, doctor_id):
        try:
            doctor = DoctorProfile.objects.get(id=doctor_id)
        except DoctorProfile.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Doctor not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        if doctor.approval_status == 'REJECTED':
            return Response({
                'success': False,
                'message': 'Doctor is already rejected'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        rejection_reason = request.data.get('rejection_reason', '')
        if not rejection_reason:
            return Response({
                'success': False,
                'message': 'Rejection reason is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        doctor.approval_status = 'REJECTED'
        doctor.rejection_reason = rejection_reason
        doctor.save()
        
        return Response({
            'success': True,
            'message': f'Dr. {doctor.user.get_full_name()} rejected',
            'data': RejectedDoctorSerializer(doctor).data
        })


# ============ Appointment Management ============

class AdminAppointmentListView(generics.ListAPIView):
    """
    API endpoint for listing all appointments.
    """
    permission_classes = [IsAdminUser]
    serializer_class = AdminAppointmentSerializer
    
    @swagger_auto_schema(
        operation_description="List all appointments",
        manual_parameters=[
            openapi.Parameter(
                'status', openapi.IN_QUERY,
                description="Filter by status",
                type=openapi.TYPE_STRING
            ),
            openapi.Parameter(
                'date', openapi.IN_QUERY,
                description="Filter by date (YYYY-MM-DD)",
                type=openapi.TYPE_STRING
            ),
        ],
        tags=['Admin']
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    def get_queryset(self):
        queryset = Appointment.objects.all()
        
        # Filter by status
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # Filter by date
        date = self.request.query_params.get('date')
        if date:
            queryset = queryset.filter(time_slot__date=date)
        
        return queryset.order_by('-booked_at')


# ============ Template-Based Views for Admin Dashboard ============

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages


def is_admin(user):
    """Check if user is an admin."""
    return user.is_authenticated and user.role == 'ADMIN'


def admin_login_page(request):
    """Render admin login page and handle login."""
    if request.user.is_authenticated and request.user.role == 'ADMIN':
        return redirect('admin_dashboard_page')
    
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        user = authenticate(request, email=email, password=password)
        
        if user is not None:
            if user.role == 'ADMIN':
                login(request, user)
                return redirect('admin_dashboard_page')
            else:
                return render(request, 'admin_app/login.html', {
                    'error': 'Access denied. Admin privileges required.'
                })
        else:
            return render(request, 'admin_app/login.html', {
                'error': 'Invalid email or password.'
            })
    
    return render(request, 'admin_app/login.html')


@login_required(login_url='/admin-app/dashboard/login/')
@user_passes_test(is_admin, login_url='/admin-app/dashboard/login/')
def admin_dashboard_page(request):
    """Render admin dashboard with statistics."""
    stats = {
        'total_users': CustomUser.objects.filter(role='USER').count(),
        'total_doctors': CustomUser.objects.filter(role='DOCTOR').count(),
        'pending_doctors': DoctorProfile.objects.filter(approval_status='PENDING').count(),
        'approved_doctors': DoctorProfile.objects.filter(approval_status='APPROVED').count(),
        'rejected_doctors': DoctorProfile.objects.filter(approval_status='REJECTED').count(),
        'total_appointments': Appointment.objects.count(),
        'pending_appointments': Appointment.objects.filter(status='PENDING').count(),
        'completed_appointments': Appointment.objects.filter(status='COMPLETED').count(),
        'total_predictions': DiabetesPrediction.objects.count(),
    }
    
    return render(request, 'admin_app/dashboard.html', {
        'stats': stats,
        'active_page': 'dashboard'
    })


@login_required(login_url='/admin-app/dashboard/login/')
@user_passes_test(is_admin, login_url='/admin-app/dashboard/login/')
def admin_users_page(request):
    """Render users list page."""
    users = CustomUser.objects.filter(role='USER').order_by('-date_joined')
    
    return render(request, 'admin_app/users.html', {
        'users': users,
        'active_page': 'users'
    })


@login_required(login_url='/admin-app/dashboard/login/')
@user_passes_test(is_admin, login_url='/admin-app/dashboard/login/')
def toggle_user_status(request, user_id):
    """Toggle user active status."""
    if request.method == 'POST':
        user = get_object_or_404(CustomUser, id=user_id)
        if user.role != 'ADMIN':
            user.is_active = not user.is_active
            user.save()
            status_text = 'activated' if user.is_active else 'deactivated'
            messages.success(request, f'{user.get_full_name()} has been {status_text}.')
    
    return redirect('admin_users_page')


@login_required(login_url='/admin-app/dashboard/login/')
@user_passes_test(is_admin, login_url='/admin-app/dashboard/login/')
def admin_pending_doctors_page(request):
    """Render pending doctors page."""
    doctors = DoctorProfile.objects.filter(approval_status='PENDING').order_by('-created_at')
    
    return render(request, 'admin_app/pending_doctors.html', {
        'doctors': doctors,
        'active_page': 'pending_doctors'
    })


@login_required(login_url='/admin-app/dashboard/login/')
@user_passes_test(is_admin, login_url='/admin-app/dashboard/login/')
def admin_approved_doctors_page(request):
    """Render approved doctors page."""
    doctors = DoctorProfile.objects.filter(approval_status='APPROVED').order_by('-approval_date')
    
    return render(request, 'admin_app/approved_doctors.html', {
        'doctors': doctors,
        'active_page': 'approved_doctors'
    })


@login_required(login_url='/admin-app/dashboard/login/')
@user_passes_test(is_admin, login_url='/admin-app/dashboard/login/')
def admin_rejected_doctors_page(request):
    """Render rejected doctors page."""
    doctors = DoctorProfile.objects.filter(approval_status='REJECTED').order_by('-created_at')
    
    return render(request, 'admin_app/rejected_doctors.html', {
        'doctors': doctors,
        'active_page': 'rejected_doctors'
    })


@login_required(login_url='/admin-app/dashboard/login/')
@user_passes_test(is_admin, login_url='/admin-app/dashboard/login/')
def approve_doctor_action(request, doctor_id):
    """Approve a doctor."""
    if request.method == 'POST':
        doctor = get_object_or_404(DoctorProfile, id=doctor_id)
        doctor.approval_status = 'APPROVED'
        doctor.approval_date = timezone.now()
        doctor.save()
        
        # Activate doctor's user account
        doctor.user.is_active = True
        doctor.user.save()
        
        messages.success(request, f'Dr. {doctor.user.get_full_name()} has been approved.')
    
    return redirect('admin_pending_doctors_page')


@login_required(login_url='/admin-app/dashboard/login/')
@user_passes_test(is_admin, login_url='/admin-app/dashboard/login/')
def reject_doctor_action(request, doctor_id):
    """Reject a doctor."""
    if request.method == 'POST':
        doctor = get_object_or_404(DoctorProfile, id=doctor_id)
        rejection_reason = request.POST.get('rejection_reason', '')
        
        doctor.approval_status = 'REJECTED'
        doctor.rejection_reason = rejection_reason
        doctor.save()
        
        messages.success(request, f'Dr. {doctor.user.get_full_name()} has been rejected.')
    
    return redirect('admin_pending_doctors_page')


@login_required(login_url='/admin-app/dashboard/login/')
@user_passes_test(is_admin, login_url='/admin-app/dashboard/login/')
def admin_bookings_page(request):
    """Render bookings page."""
    bookings = Appointment.objects.all().order_by('-booked_at')
    
    return render(request, 'admin_app/bookings.html', {
        'bookings': bookings,
        'active_page': 'bookings'
    })


def admin_logout(request):
    """Logout admin and redirect to login."""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('admin_login_page')

