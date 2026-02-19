"""
Core App Views for DiaPredict Platform

API views for user registration, authentication, doctor management,
appointments, feedback, and health predictions.
"""
from rest_framework import status, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework_simplejwt.tokens import RefreshToken
from django.utils import timezone
from django.db.models import Q, Avg
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import (
    CustomUser, UserProfile, DoctorProfile,
    DoctorAvailability, TimeSlot, Appointment,
    Feedback, DiabetesPrediction, XGBoostPrediction
)
from .serializers import (
    UserRegistrationSerializer, DoctorRegistrationSerializer,
    LoginSerializer, UserSerializer, UserProfileSerializer,
    UserProfileUpdateSerializer, DoctorProfileSerializer,
    DoctorProfileUpdateSerializer, DoctorListSerializer,
    DoctorAvailabilitySerializer, TimeSlotSerializer,
    TimeSlotCreateSerializer, AppointmentSerializer,
    AppointmentCreateSerializer, AppointmentUpdateSerializer,
    FeedbackSerializer, FeedbackCreateSerializer,
    DiabetesPredictionInputSerializer,
    DiabetesPredictionSerializer, XGBoostPredictionInputSerializer,
    XGBoostPredictionSerializer, BloodReportOCRSerializer,
    OCRResultSerializer
)
from .permissions import (
    IsAdminUser, IsDoctorUser, IsRegularUser,
    IsDoctorApproved, IsOwnerOrAdmin
)


def get_tokens_for_user(user):
    """
    Generate JWT tokens for a user.
    
    Args:
        user: CustomUser instance
        
    Returns:
        dict with refresh and access tokens
    """
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }


# ============ Authentication Views ============

class UserRegistrationView(APIView):
    """
    API endpoint for user registration.
    
    Creates a new user account with USER role.
    """
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="Register a new user account",
        request_body=UserRegistrationSerializer,
        responses={
            201: openapi.Response(
                description="User registered successfully",
                examples={
                    "application/json": {
                        "success": True,
                        "message": "User registered successfully",
                        "data": {
                            "user": {"id": 1, "email": "user@example.com"},
                            "tokens": {"access": "...", "refresh": "..."}
                        }
                    }
                }
            ),
            400: "Validation error"
        },
        tags=['Authentication']
    )
    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            tokens = get_tokens_for_user(user)
            
            # Create empty user profile
            UserProfile.objects.create(user=user)
            
            return Response({
                'success': True,
                'message': 'User registered successfully',
                'data': {
                    'user': UserSerializer(user).data,
                    'tokens': tokens
                }
            }, status=status.HTTP_201_CREATED)
        
        return Response({
            'success': False,
            'message': 'Registration failed',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


class DoctorRegistrationView(APIView):
    """
    API endpoint for doctor registration.
    
    Creates a new doctor account (inactive until admin approval).
    """
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="Register a new doctor account (pending approval)",
        request_body=DoctorRegistrationSerializer,
        responses={
            201: openapi.Response(
                description="Doctor registration submitted",
                examples={
                    "application/json": {
                        "success": True,
                        "message": "Doctor registration submitted. Pending admin approval.",
                        "data": {"email": "doctor@example.com"}
                    }
                }
            ),
            400: "Validation error"
        },
        tags=['Authentication']
    )
    def post(self, request):
        serializer = DoctorRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            
            return Response({
                'success': True,
                'message': 'Doctor registration submitted. Pending admin approval.',
                'data': {
                    'email': user.email,
                    'status': 'pending_approval'
                }
            }, status=status.HTTP_201_CREATED)
        
        return Response({
            'success': False,
            'message': 'Registration failed',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    """
    API endpoint for user login.
    
    Authenticates user and returns JWT tokens.
    """
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="Login with email and password",
        request_body=LoginSerializer,
        responses={
            200: openapi.Response(
                description="Login successful",
                examples={
                    "application/json": {
                        "success": True,
                        "message": "Login successful",
                        "data": {
                            "user": {"id": 1, "email": "user@example.com", "role": "USER"},
                            "tokens": {"access": "...", "refresh": "..."}
                        }
                    }
                }
            ),
            401: "Invalid credentials"
        },
        tags=['Authentication']
    )
    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            user = serializer.validated_data['user']
            tokens = get_tokens_for_user(user)
            
            return Response({
                'success': True,
                'message': 'Login successful',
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


# ============ User Profile Views ============

class UserProfileView(APIView):
    """
    API endpoint for viewing and updating user profile.
    """
    permission_classes = [IsAuthenticated, IsRegularUser]
    
    @swagger_auto_schema(
        operation_description="Get current user's profile",
        responses={200: UserProfileSerializer},
        tags=['User']
    )
    def get(self, request):
        try:
            
            profile = request.user.user_profile
        except UserProfile.DoesNotExist:
            profile = UserProfile.objects.create(user=request.user)
        
        serializer = UserProfileSerializer(profile)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    @swagger_auto_schema(
        operation_description="Update current user's profile",
        request_body=UserProfileUpdateSerializer,
        responses={200: UserProfileSerializer},
        tags=['User']
    )
    def put(self, request):
        try:
            profile = request.user.user_profile
        except UserProfile.DoesNotExist:
            profile = UserProfile.objects.create(user=request.user)
        
        serializer = UserProfileUpdateSerializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'message': 'Profile updated successfully',
                'data': UserProfileSerializer(profile).data
            })
        
        return Response({
            'success': False,
            'message': 'Update failed',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


# ============ Doctor Views ============


class MedicalHistoryView(APIView):
    """
    API endpoint for viewing and updating user's medical history.
    """
    permission_classes = [IsAuthenticated, IsRegularUser]
    
    @swagger_auto_schema(
        operation_description="Get user's medical history (past consultations and doctors)",
        responses={200: openapi.Response(description="Appointment and Doctor history")},
        tags=['User']
    )
    def get(self, request):
        # Fetch completed appointments
        past_appointments = Appointment.objects.filter(
            user=request.user,
            status='COMPLETED'
        ).order_by('-time_slot__date', '-time_slot__start_time')

        # Get unique doctors from these appointments
        doctor_ids = past_appointments.values_list('doctor_id', flat=True).distinct()
        consulted_doctors = DoctorProfile.objects.filter(id__in=doctor_ids)

        return Response({
            'success': True,
            'message': 'Medical history retrieved successfully',
            'data': {
                'appointments': AppointmentSerializer(past_appointments, many=True).data,
                'consulted_doctors': DoctorListSerializer(consulted_doctors, many=True).data
            }
        })

    

class ApprovedDoctorListView(generics.ListAPIView):
    """
    API endpoint for listing approved doctors.
    
    Users can view all approved doctors to book appointments.
    """
    permission_classes = [IsAuthenticated, IsRegularUser]
    serializer_class = DoctorListSerializer
    
    @swagger_auto_schema(
        operation_description="List all approved doctors",
        manual_parameters=[
            openapi.Parameter(
                'city', openapi.IN_QUERY,
                description="Filter by city",
                type=openapi.TYPE_STRING
            ),
        ],
        tags=['User']
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    def get_queryset(self):
        queryset = DoctorProfile.objects.filter(
            approval_status='APPROVED',
            user__is_active=True
        )
        
        # Filter by city
        city = self.request.query_params.get('city')
        if city:
            queryset = queryset.filter(city__icontains=city)
        
        return queryset


class DoctorTimeSlotsView(APIView):
    """
    API endpoint for viewing a doctor's available time slots.
    """
    permission_classes = [IsAuthenticated, IsRegularUser]
    
    @swagger_auto_schema(
        operation_description="Get available time slots for a doctor",
        manual_parameters=[
            openapi.Parameter(
                'date', openapi.IN_QUERY,
                description="Filter by date (YYYY-MM-DD)",
                type=openapi.TYPE_STRING
            ),
        ],
        responses={200: TimeSlotSerializer(many=True)},
        tags=['User']
    )
    def get(self, request, doctor_id):
        try:
            doctor = DoctorProfile.objects.get(
                id=doctor_id,
                approval_status='APPROVED'
            )
        except DoctorProfile.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Doctor not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        queryset = TimeSlot.objects.filter(
            doctor=doctor,
            status='AVAILABLE',
            date__gte=timezone.now().date()
        )
        
        # Filter by date
        date = request.query_params.get('date')
        if date:
            queryset = queryset.filter(date=date)
        
        serializer = TimeSlotSerializer(queryset, many=True)
        return Response({
            'success': True,
            'data': {
                'doctor': DoctorListSerializer(doctor).data,
                'time_slots': serializer.data
            }
        })


# ============ Doctor Profile & Availability Views ============

class DoctorProfileView(APIView):
    """
    API endpoint for doctor's own profile management.
    """
    permission_classes = [IsAuthenticated, IsDoctorUser]
    parser_classes = [MultiPartParser, FormParser]
    
    @swagger_auto_schema(
        operation_description="Get doctor's profile",
        responses={200: DoctorProfileSerializer},
        tags=['Doctor']
    )
    def get(self, request):
        try:
            profile = request.user.doctor_profile
        except DoctorProfile.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Doctor profile not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = DoctorProfileSerializer(profile)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    @swagger_auto_schema(
        operation_description="Update doctor's profile",
        request_body=DoctorProfileUpdateSerializer,
        responses={200: DoctorProfileSerializer},
        tags=['Doctor']
    )
    def put(self, request):
        try:
            profile = request.user.doctor_profile
        except DoctorProfile.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Doctor profile not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = DoctorProfileUpdateSerializer(
            profile, data=request.data, partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'message': 'Profile updated successfully',
                'data': DoctorProfileSerializer(profile).data
            })
        
        return Response({
            'success': False,
            'message': 'Update failed',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


class DoctorAvailabilityView(APIView):
    """
    API endpoint for managing doctor's availability.
    """
    permission_classes = [IsAuthenticated, IsDoctorApproved]
    
    @swagger_auto_schema(
        operation_description="Get doctor's availability schedule",
        responses={200: DoctorAvailabilitySerializer(many=True)},
        tags=['Doctor']
    )
    def get(self, request):
        availabilities = DoctorAvailability.objects.filter(
            doctor=request.user.doctor_profile
        )
        serializer = DoctorAvailabilitySerializer(availabilities, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    @swagger_auto_schema(
        operation_description="Add or update availability",
        request_body=DoctorAvailabilitySerializer,
        responses={201: DoctorAvailabilitySerializer},
        tags=['Doctor']
    )
    def post(self, request):
        serializer = DoctorAvailabilitySerializer(data=request.data)
        if serializer.is_valid():
            # Update if exists, create if not
            availability, created = DoctorAvailability.objects.update_or_create(
                doctor=request.user.doctor_profile,
                day_of_week=serializer.validated_data['day_of_week'],
                defaults={
                    'start_time': serializer.validated_data['start_time'],
                    'end_time': serializer.validated_data['end_time'],
                    'is_available': serializer.validated_data.get('is_available', True)
                }
            )
            
            return Response({
                'success': True,
                'message': 'Availability saved successfully',
                'data': DoctorAvailabilitySerializer(availability).data
            }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)
        
        return Response({
            'success': False,
            'message': 'Invalid data',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


class DoctorTimeSlotsManageView(APIView):
    """
    API endpoint for managing doctor's time slots.
    """
    permission_classes = [IsAuthenticated, IsDoctorApproved]
    
    @swagger_auto_schema(
        operation_description="Get doctor's time slots",
        manual_parameters=[
            openapi.Parameter(
                'date', openapi.IN_QUERY,
                description="Filter by date (YYYY-MM-DD)",
                type=openapi.TYPE_STRING
            ),
            openapi.Parameter(
                'status', openapi.IN_QUERY,
                description="Filter by status (AVAILABLE, BOOKED, BLOCKED)",
                type=openapi.TYPE_STRING
            ),
        ],
        responses={200: TimeSlotSerializer(many=True)},
        tags=['Doctor']
    )
    def get(self, request):
        queryset = TimeSlot.objects.filter(
            doctor=request.user.doctor_profile
        )
        
        # Filter by date
        date = request.query_params.get('date')
        if date:
            queryset = queryset.filter(date=date)
        
        # Filter by status
        slot_status = request.query_params.get('status')
        if slot_status:
            queryset = queryset.filter(status=slot_status)
        
        serializer = TimeSlotSerializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    @swagger_auto_schema(
        operation_description="Create a new time slot",
        request_body=TimeSlotCreateSerializer,
        responses={201: TimeSlotSerializer},
        tags=['Doctor']
    )
    def post(self, request):
        serializer = TimeSlotCreateSerializer(data=request.data)
        if serializer.is_valid():
            # Check for duplicate
            existing = TimeSlot.objects.filter(
                doctor=request.user.doctor_profile,
                date=serializer.validated_data['date'],
                start_time=serializer.validated_data['start_time']
            ).exists()
            
            if existing:
                return Response({
                    'success': False,
                    'message': 'Time slot already exists for this date and time'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            time_slot = TimeSlot.objects.create(
                doctor=request.user.doctor_profile,
                **serializer.validated_data
            )
            
            return Response({
                'success': True,
                'message': 'Time slot created successfully',
                'data': TimeSlotSerializer(time_slot).data
            }, status=status.HTTP_201_CREATED)
        
        return Response({
            'success': False,
            'message': 'Invalid data',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_description="Delete a specific time slot",
        manual_parameters=[
            openapi.Parameter(
                'slot_id', openapi.IN_PATH,
                description="ID of the time slot to delete",
                type=openapi.TYPE_INTEGER
            ),
        ],
        responses={200: openapi.Response(description='Time slot deleted'),
                   400: 'Bad request', 404: 'Not found'},
        tags=['Doctor']
    )
    def delete(self, request, slot_id):
        """
        Delete a time slot owned by the requesting doctor.

        Only non-booked time slots can be deleted to avoid removing
        appointments unexpectedly.
        """
        try:
            time_slot = TimeSlot.objects.get(id=slot_id, doctor=request.user.doctor_profile)
        except TimeSlot.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Time slot not found'
            }, status=status.HTTP_404_NOT_FOUND)

        if time_slot.status == 'BOOKED':
            return Response({
                'success': False,
                'message': 'Cannot delete a booked time slot'
            }, status=status.HTTP_400_BAD_REQUEST)

        time_slot.delete()
        return Response({
            'success': True,
            'message': 'Time slot deleted successfully'
        }, status=status.HTTP_200_OK)


# ============ Appointment Views ============

class UserAppointmentView(APIView):
    """
    API endpoint for user appointments.
    """
    permission_classes = [IsAuthenticated, IsRegularUser]
    
    @swagger_auto_schema(
        operation_description="Get user's appointments",
        manual_parameters=[
            openapi.Parameter(
                'status', openapi.IN_QUERY,
                description="Filter by status",
                type=openapi.TYPE_STRING
            ),
        ],
        responses={200: AppointmentSerializer(many=True)},
        tags=['User']
    )
    def get(self, request):
        queryset = Appointment.objects.filter(user=request.user)
        
        # Filter by status
        status_filter = request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        serializer = AppointmentSerializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    @swagger_auto_schema(
        operation_description="Book a new appointment",
        request_body=AppointmentCreateSerializer,
        responses={201: AppointmentSerializer},
        tags=['User']
    )
    def post(self, request):
        serializer = AppointmentCreateSerializer(data=request.data)
        if serializer.is_valid():
            # Check if doctor is approved
            doctor = serializer.validated_data['doctor']
            if not doctor.is_approved:
                return Response({
                    'success': False,
                    'message': 'Doctor is not available for appointments'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Create appointment
            appointment = Appointment.objects.create(
                user=request.user,
                **serializer.validated_data
            )
            
            # Mark time slot as booked
            time_slot = serializer.validated_data['time_slot']
            time_slot.status = 'BOOKED'
            time_slot.save()
            
            return Response({
                'success': True,
                'message': 'Appointment booked successfully',
                'data': AppointmentSerializer(appointment).data
            }, status=status.HTTP_201_CREATED)
        
        return Response({
            'success': False,
            'message': 'Booking failed',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


class UserAppointmentDetailView(APIView):
    """
    API endpoint for viewing/cancelling individual appointments.
    """
    permission_classes = [IsAuthenticated, IsRegularUser]
    
    @swagger_auto_schema(
        operation_description="Get appointment details",
        responses={200: AppointmentSerializer},
        tags=['User']
    )
    def get(self, request, appointment_id):
        try:
            appointment = Appointment.objects.get(
                id=appointment_id,
                user=request.user
            )
        except Appointment.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Appointment not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = AppointmentSerializer(appointment)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    @swagger_auto_schema(
        operation_description="Cancel an appointment",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'cancellation_reason': openapi.Schema(type=openapi.TYPE_STRING)
            }
        ),
        responses={200: AppointmentSerializer},
        tags=['User']
    )
    def delete(self, request, appointment_id):
        try:
            appointment = Appointment.objects.get(
                id=appointment_id,
                user=request.user,
                status__in=['PENDING', 'CONFIRMED']
            )
        except Appointment.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Appointment not found or cannot be cancelled'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Cancel appointment
        appointment.status = 'CANCELLED'
        appointment.cancellation_reason = request.data.get('cancellation_reason', '')
        appointment.save()
        
        # Free up time slot
        appointment.time_slot.status = 'AVAILABLE'
        appointment.time_slot.save()
        
        return Response({
            'success': True,
            'message': 'Appointment cancelled successfully',
            'data': AppointmentSerializer(appointment).data
        })


class DoctorAppointmentView(APIView):
    """
    API endpoint for doctor's appointments.
    """
    permission_classes = [IsAuthenticated, IsDoctorApproved]
    
    @swagger_auto_schema(
        operation_description="Get doctor's appointments",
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
        responses={200: AppointmentSerializer(many=True)},
        tags=['Doctor']
    )
    def get(self, request):
        queryset = Appointment.objects.filter(
            doctor=request.user.doctor_profile
        )
        
        # Filter by status
        status_filter = request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # Filter by date
        date = request.query_params.get('date')
        if date:
            queryset = queryset.filter(time_slot__date=date)
        
        serializer = AppointmentSerializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })


class DoctorAppointmentUpdateView(APIView):
    """
    API endpoint for updating appointment status by doctor.
    """
    permission_classes = [IsAuthenticated, IsDoctorApproved]
    
    @swagger_auto_schema(
        operation_description="Update appointment status",
        request_body=AppointmentUpdateSerializer,
        responses={200: AppointmentSerializer},
        tags=['Doctor']
    )
    def patch(self, request, appointment_id):
        try:
            appointment = Appointment.objects.get(
                id=appointment_id,
                doctor=request.user.doctor_profile
            )
        except Appointment.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Appointment not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = AppointmentUpdateSerializer(
            appointment, data=request.data, partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'message': 'Appointment updated successfully',
                'data': AppointmentSerializer(appointment).data
            })
        
        return Response({
            'success': False,
            'message': 'Update failed',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


# ============ Feedback Views ============

class UserFeedbackView(APIView):
    """
    API endpoint for submitting feedback.
    """
    permission_classes = [IsAuthenticated, IsRegularUser]
    
    @swagger_auto_schema(
        operation_description="Submit feedback for a completed appointment",
        request_body=FeedbackCreateSerializer,
        responses={201: FeedbackSerializer},
        tags=['User']
    )
    def post(self, request):
        serializer = FeedbackCreateSerializer(data=request.data)
        if serializer.is_valid():
            # Verify appointment belongs to user
            appointment = serializer.validated_data['appointment']
            if appointment.user != request.user:
                return Response({
                    'success': False,
                    'message': 'You can only submit feedback for your own appointments'
                }, status=status.HTTP_403_FORBIDDEN)
            
            feedback = serializer.save()
            return Response({
                'success': True,
                'message': 'Feedback submitted successfully',
                'data': FeedbackSerializer(feedback).data
            }, status=status.HTTP_201_CREATED)
        
        return Response({
            'success': False,
            'message': 'Submission failed',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


class DoctorFeedbackView(APIView):
    """
    API endpoint for viewing doctor's feedback.
    """
    permission_classes = [IsAuthenticated, IsDoctorApproved]
    
    @swagger_auto_schema(
        operation_description="Get feedback received by doctor with breakdown",
        responses={200: openapi.Response(description="Feedback list and rating breakdown")},
        tags=['Doctor']
    )
    def get(self, request):
        feedbacks = Feedback.objects.filter(
            appointment__doctor=request.user.doctor_profile
        )
        
        # Calculate average rating
        avg_rating = feedbacks.aggregate(Avg('rating'))['rating__avg']
        
        # Calculate rating breakdown
        breakdown = {
            '5': feedbacks.filter(rating=5).count(),
            '4': feedbacks.filter(rating=4).count(),
            '3': feedbacks.filter(rating=3).count(),
            '2': feedbacks.filter(rating=2).count(),
            '1': feedbacks.filter(rating=1).count(),
        }
        
        serializer = FeedbackSerializer(feedbacks, many=True)
        return Response({
            'success': True,
            'data': {
                'average_rating': round(avg_rating, 2) if avg_rating else None,
                'total_feedbacks': feedbacks.count(),
                'breakdown': breakdown,
                'feedbacks': serializer.data
            }
        })



class DoctorRatingsView(APIView):
    """
    API endpoint to get aggregated ratings and recent feedbacks for any doctor.
    """
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        operation_description="Get aggregated ratings and recent feedbacks for a doctor",
        responses={200: openapi.Response(description="Rating summary and recent feedbacks")},
        tags=['User']
    )
    def get(self, request, doctor_id):
        try:
            doctor = DoctorProfile.objects.get(id=doctor_id, approval_status='APPROVED')
        except DoctorProfile.DoesNotExist:
            return Response({'success': False, 'message': 'Doctor not found'}, status=status.HTTP_404_NOT_FOUND)

        feedbacks = Feedback.objects.filter(appointment__doctor=doctor).order_by('-created_at')
        avg_rating = feedbacks.aggregate(Avg('rating'))['rating__avg']
        
        # Calculate rating breakdown
        breakdown = {
            '5': feedbacks.filter(rating=5).count(),
            '4': feedbacks.filter(rating=4).count(),
            '3': feedbacks.filter(rating=3).count(),
            '2': feedbacks.filter(rating=2).count(),
            '1': feedbacks.filter(rating=1).count(),
        }

        serializer = FeedbackSerializer(feedbacks[:5], many=True)

        return Response({
            'success': True,
            'data': {
                'doctor_id': doctor.id,
                'full_name': doctor.user.get_full_name(),
                'average_rating': round(avg_rating, 2) if avg_rating else None,
                'rating_count': feedbacks.count(),
                'breakdown': breakdown,
                'recent_feedbacks': serializer.data
            }
        })


class DoctorFeedbacksListView(generics.ListAPIView):
    """
    API endpoint to get all feedbacks for a specific doctor with pagination.
    """
    permission_classes = [IsAuthenticated]
    serializer_class = FeedbackSerializer

    @swagger_auto_schema(
        operation_description="Get all feedbacks for a specific doctor (paginated)",
        tags=['User']
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        doctor_id = self.kwargs.get('doctor_id')
        return Feedback.objects.filter(
            appointment__doctor_id=doctor_id
        ).order_by('-created_at')


class TopRatedDoctorsView(generics.ListAPIView):
    """
    API endpoint to get top rated doctors.
    """
    permission_classes = [IsAuthenticated]
    serializer_class = DoctorListSerializer

    @swagger_auto_schema(
        operation_description="Get list of top-rated doctors",
        tags=['User']
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        return DoctorProfile.objects.filter(
            approval_status='APPROVED',
            user__is_active=True
        ).annotate(
            avg_rating=Avg('appointments__feedback__rating')
        ).filter(
            avg_rating__isnull=False
        ).order_by('-avg_rating')[:10]



# ============ Medical History Views ============

# ============ Diabetes Prediction Views ============

class DiabetesPredictionView(APIView):
    """
    API endpoint for diabetes prediction.
    
    Note: ML integration will be added later.
    Currently returns a placeholder response.
    """
    permission_classes = [IsAuthenticated, IsRegularUser]
    
    @swagger_auto_schema(
        operation_description="Get user's prediction history",
        responses={200: DiabetesPredictionSerializer(many=True)},
        tags=['Prediction']
    )
    def get(self, request):
        predictions = DiabetesPrediction.objects.filter(user=request.user)
        serializer = DiabetesPredictionSerializer(predictions, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    @swagger_auto_schema(
        operation_description="Submit health parameters for diabetes prediction",
        request_body=DiabetesPredictionInputSerializer,
        responses={
            200: openapi.Response(
                description="Prediction result",
                examples={
                    "application/json": {
                        "success": True,
                        "message": "Prediction completed",
                        "data": {
                            "prediction": "Non-Diabetic",
                            "probability": 0.25,
                            "risk_level": "LOW"
                        }
                    }
                }
            )
        },
        tags=['Prediction']
    )
    def post(self, request):
        serializer = DiabetesPredictionInputSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.validated_data
            
            # Placeholder prediction logic
            # TODO: Replace with actual ML model prediction
            # For now, using a simple rule-based approach
            glucose = data['glucose']
            bmi = data['bmi']
            age = data['age']
            
            # Simple risk scoring (placeholder)
            risk_score = 0
            if glucose > 140:
                risk_score += 0.3
            if bmi > 30:
                risk_score += 0.2
            if age > 45:
                risk_score += 0.2
            if data['diabetes_pedigree_function'] > 0.5:
                risk_score += 0.15
            if data['blood_pressure'] > 90:
                risk_score += 0.15
            
            # Determine prediction
            probability = min(risk_score, 0.99)
            prediction_result = probability >= 0.5
            
            # Determine risk level
            if probability < 0.3:
                risk_level = 'LOW'
            elif probability < 0.6:
                risk_level = 'MEDIUM'
            else:
                risk_level = 'HIGH'
            
            # Save prediction
            prediction = DiabetesPrediction.objects.create(
                user=request.user,
                pregnancies=data['pregnancies'],
                glucose=data['glucose'],
                blood_pressure=data['blood_pressure'],
                skin_thickness=data['skin_thickness'],
                insulin=data['insulin'],
                bmi=data['bmi'],
                diabetes_pedigree_function=data['diabetes_pedigree_function'],
                age=data['age'],
                prediction_result=prediction_result,
                probability_score=probability,
                risk_level=risk_level
            )
            
            return Response({
                'success': True,
                'message': 'Prediction completed',
                'data': {
                    'id': prediction.id,
                    'prediction': prediction.prediction_label,
                    'probability': round(probability, 4),
                    'risk_level': risk_level,
                    'risk_level_display': prediction.get_risk_level_display(),
                    'created_at': prediction.created_at
                }
            })
        
        return Response({
            'success': False,
            'message': 'Invalid input parameters',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


class HealthParametersView(APIView):
    """
    API endpoint for submitting health parameters.
    This is an alias for the prediction endpoint for clarity.
    """
    permission_classes = [IsAuthenticated, IsRegularUser]
    
    @swagger_auto_schema(
        operation_description="Submit health parameters (same as prediction)",
        request_body=DiabetesPredictionInputSerializer,
        responses={200: DiabetesPredictionSerializer},
        tags=['User']
    )
    def post(self, request):
        # Redirect to prediction view
        prediction_view = DiabetesPredictionView()
        prediction_view.request = request
        return prediction_view.post(request)


# ============ XGBoost Prediction Views ============

class XGBoostPredictionView(APIView):
    """
    API endpoint for diabetes prediction using XGBoost model.
    
    Uses the pre-trained XGBoost model for more accurate predictions
    based on clinical health parameters.
    """
    permission_classes = [IsAuthenticated, IsRegularUser]
    
    @swagger_auto_schema(
        operation_description="Get user's XGBoost prediction history",
        responses={200: XGBoostPredictionSerializer(many=True)},
        tags=['Prediction']
    )
    def get(self, request):
        predictions = XGBoostPrediction.objects.filter(user=request.user)
        serializer = XGBoostPredictionSerializer(predictions, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    @swagger_auto_schema(
        operation_description="Submit health parameters for XGBoost diabetes prediction",
        request_body=XGBoostPredictionInputSerializer,
        responses={
            200: openapi.Response(
                description="Prediction result",
                examples={
                    "application/json": {
                        "success": True,
                        "message": "Prediction completed",
                        "data": {
                            "prediction": "Non-Diabetic",
                            "probability": 0.25,
                            "risk_level": "LOW"
                        }
                    }
                }
            )
        },
        tags=['Prediction']
    )
    def post(self, request):
        serializer = XGBoostPredictionInputSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.validated_data
            
            try:
                # Import predictor here to avoid circular imports
                from .predictor import get_predictor
                predictor = get_predictor()
                
                # Make prediction using XGBoost model
                result = predictor.predict(
                    gender=data['gender'],
                    age=data['age'],
                    hypertension=data['hypertension'],
                    heart_disease=data['heart_disease'],
                    smoking_history=data['smoking_history'],
                    bmi=data['bmi'],
                    hba1c_level=data['hba1c_level'],
                    blood_glucose_level=data['blood_glucose_level']
                )
                
                # Save prediction to database
                prediction = XGBoostPrediction.objects.create(
                    user=request.user,
                    gender=data['gender'],
                    age=data['age'],
                    hypertension=bool(data['hypertension']),
                    heart_disease=bool(data['heart_disease']),
                    smoking_history=data['smoking_history'],
                    bmi=data['bmi'],
                    hba1c_level=data['hba1c_level'],
                    blood_glucose_level=data['blood_glucose_level'],
                    prediction_result=result['prediction_result'],
                    probability_score=result['probability'],
                    risk_level=result['risk_level']
                )
                
                return Response({
                    'success': True,
                    'message': 'Prediction completed using XGBoost model',
                    'data': {
                        'id': prediction.id,
                        'prediction': result['prediction_label'],
                        'probability': round(result['probability'], 4),
                        'risk_level': result['risk_level'],
                        'risk_level_display': prediction.get_risk_level_display(),
                        'created_at': prediction.created_at
                    }
                })
                
            except RuntimeError as e:
                return Response({
                    'success': False,
                    'message': f'Prediction failed: {str(e)}',
                    'error': 'MODEL_ERROR'
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        return Response({
            'success': False,
            'message': 'Invalid input parameters',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

class BloodReportOCRView(APIView):
    """
    API endpoint for extracting health parameters from blood report images.
    """
    permission_classes = [IsAuthenticated, IsRegularUser]
    parser_classes = [MultiPartParser, FormParser]
    
    @swagger_auto_schema(
        operation_description="Upload a blood report image to extract health values",
        request_body=BloodReportOCRSerializer,
        responses={
            200: openapi.Response(
                description="OCR extraction results",
                examples={
                    "application/json": {
                        "success": True,
                        "data": {
                            "extracted_text": "...",
                            "values": {
                                "glucose": "120",
                                "hba1c": "6.5",
                                "insulin": "15",
                                "bmi": "24.5",
                                "blood_pressure": "120/80",
                                "age": "45",
                                "gender": "Male"
                            }
                        }
                    }
                }
            )
        },
        tags=['OCR']
    )
    def post(self, request):
        serializer = BloodReportOCRSerializer(data=request.data)
        if serializer.is_valid():
            report_image = serializer.validated_data['report_image']
            
            # Save temporary file for processing
            import uuid
            import os
            from django.conf import settings
            
            # Ensure media/temp directory exists
            temp_dir = os.path.join(settings.MEDIA_ROOT, 'temp_ocr')
            if not os.path.exists(temp_dir):
                os.makedirs(temp_dir)
            
            # Generate unique filename
            ext = os.path.splitext(report_image.name)[1]
            temp_filename = f"{uuid.uuid4()}{ext}"
            temp_path = os.path.join(temp_dir, temp_filename)
            
            # Save the file
            with open(temp_path, 'wb+') as destination:
                for chunk in report_image.chunks():
                    destination.write(chunk)
            
            try:
                # Process the report
                from .ocr_utils import process_report
                result = process_report(temp_path)
                
                if result['success']:
                    return Response({
                        'success': True,
                        'message': 'OCR extraction completed successfully',
                        'data': {
                            'extracted_text': result['extracted_text'],
                            'values': result['values']
                        }
                    })
                else:
                    return Response({
                        'success': False,
                        'message': result.get('error', 'OCR extraction failed'),
                    }, status=status.HTTP_400_BAD_REQUEST)
                    
            except Exception as e:
                return Response({
                    'success': False,
                    'message': f'OCR processing failed: {str(e)}',
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            finally:
                # Always cleanup
                if os.path.exists(temp_path):
                    try:
                        os.remove(temp_path)
                    except:
                        pass
        
        return Response({
            'success': False,
            'message': 'Invalid file upload',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

