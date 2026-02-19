# Backend Enhancements: Medical History & Nearby Doctors

## 📋 Overview

This document provides implementation details for adding two key features to your DiaPredict backend:
1. **Medical History Module** - Track comprehensive patient medical records
2. **Nearby Doctor Search** - Location-based doctor discovery using GPS coordinates

---

## 🏥 FEATURE 1: Medical History Module

### Current Status
- ❌ MedicalHistory model was previously removed (line 378 in models.py)
- ✅ Prediction history exists (DiabetesPrediction, XGBoostPrediction)
- ❌ No comprehensive medical history tracking

### What to Add

#### 1. Medical History Model (`core_app/models.py`)

Add this model after the Feedback model:

```python
class MedicalHistory(models.Model):
    """
    Comprehensive medical history for users.
    Tracks chronic conditions, medications, allergies, and family history.
    """
    
    BLOOD_GROUP_CHOICES = [
        ('A+', 'A Positive'),
        ('A-', 'A Negative'),
        ('B+', 'B Positive'),
        ('B-', 'B Negative'),
        ('AB+', 'AB Positive'),
        ('AB-', 'AB Negative'),
        ('O+', 'O Positive'),
        ('O-', 'O Negative'),
    ]
    
    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='medical_history',
        limit_choices_to={'role': 'USER'}
    )
    
    # Chronic Conditions
    has_diabetes = models.BooleanField(default=False, verbose_name='Has Diabetes')
    has_hypertension = models.BooleanField(default=False, verbose_name='Has Hypertension')
    has_heart_disease = models.BooleanField(default=False, verbose_name='Has Heart Disease')
    has_kidney_disease = models.BooleanField(default=False, verbose_name='Has Kidney Disease')
    other_conditions = models.TextField(blank=True, verbose_name='Other Medical Conditions')
    
    # Medications
    current_medications = models.TextField(blank=True, verbose_name='Current Medications')
    
    # Allergies
    allergies = models.TextField(blank=True, verbose_name='Known Allergies')
    
    # Family History
    family_diabetes_history = models.BooleanField(
        default=False, 
        verbose_name='Family History of Diabetes'
    )
    family_heart_disease_history = models.BooleanField(
        default=False, 
        verbose_name='Family History of Heart Disease'
    )
    
    # Lifestyle
    smoking_status = models.CharField(
        max_length=20,
        choices=[
            ('never', 'Never'),
            ('former', 'Former Smoker'),
            ('current', 'Current Smoker'),
        ],
        default='never',
        verbose_name='Smoking Status'
    )
    alcohol_consumption = models.CharField(
        max_length=20,
        choices=[
            ('none', 'None'),
            ('occasional', 'Occasional'),
            ('moderate', 'Moderate'),
            ('heavy', 'Heavy'),
        ],
        default='none',
        verbose_name='Alcohol Consumption'
    )
    exercise_frequency = models.CharField(
        max_length=20,
        choices=[
            ('none', 'None'),
            ('rarely', 'Rarely'),
            ('weekly', 'Weekly'),
            ('daily', 'Daily'),
        ],
        default='none',
        verbose_name='Exercise Frequency'
    )
    
    # Physical Measurements
    height_cm = models.FloatField(
        null=True, 
        blank=True,
        validators=[MinValueValidator(50), MaxValueValidator(250)],
        verbose_name='Height (cm)'
    )
    weight_kg = models.FloatField(
        null=True, 
        blank=True,
        validators=[MinValueValidator(20), MaxValueValidator(300)],
        verbose_name='Weight (kg)'
    )
    
    # Blood Group
    blood_group = models.CharField(
        max_length=5,
        choices=BLOOD_GROUP_CHOICES,
        blank=True,
        verbose_name='Blood Group'
    )
    
    # Notes
    additional_notes = models.TextField(blank=True, verbose_name='Additional Medical Notes')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Medical History'
        verbose_name_plural = 'Medical Histories'
    
    def __str__(self):
        return f"Medical History: {self.user.get_full_name()}"
    
    @property
    def bmi(self):
        """Calculate BMI if height and weight are available."""
        if self.height_cm and self.weight_kg:
            height_m = self.height_cm / 100
            return round(self.weight_kg / (height_m ** 2), 2)
        return None
```

#### 2. Medical History Serializer (`core_app/serializers.py`)

Add after FeedbackCreateSerializer:

```python
class MedicalHistorySerializer(serializers.ModelSerializer):
    """
    Serializer for MedicalHistory model.
    """
    user = UserSerializer(read_only=True)
    bmi = serializers.ReadOnlyField()
    
    class Meta:
        model = MedicalHistory
        fields = [
            'id', 'user', 'has_diabetes', 'has_hypertension', 
            'has_heart_disease', 'has_kidney_disease', 'other_conditions',
            'current_medications', 'allergies', 'family_diabetes_history',
            'family_heart_disease_history', 'smoking_status', 
            'alcohol_consumption', 'exercise_frequency', 'height_cm',
            'weight_kg', 'bmi', 'blood_group', 'additional_notes',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class MedicalHistoryUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for updating medical history.
    """
    class Meta:
        model = MedicalHistory
        fields = [
            'has_diabetes', 'has_hypertension', 'has_heart_disease',
            'has_kidney_disease', 'other_conditions', 'current_medications',
            'allergies', 'family_diabetes_history', 'family_heart_disease_history',
            'smoking_status', 'alcohol_consumption', 'exercise_frequency',
            'height_cm', 'weight_kg', 'blood_group', 'additional_notes'
        ]
```

#### 3. Medical History Views (`core_app/views.py`)

Add after UserProfileView:

```python
class MedicalHistoryView(APIView):
    """
    API endpoint for viewing and updating user's medical history.
    """
    permission_classes = [IsAuthenticated, IsRegularUser]
    
    @swagger_auto_schema(
        operation_description="Get current user's medical history",
        responses={200: MedicalHistorySerializer},
        tags=['User']
    )
    def get(self, request):
        try:
            medical_history = request.user.medical_history
        except MedicalHistory.DoesNotExist:
            medical_history = MedicalHistory.objects.create(user=request.user)
        
        serializer = MedicalHistorySerializer(medical_history)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    @swagger_auto_schema(
        operation_description="Update current user's medical history",
        request_body=MedicalHistoryUpdateSerializer,
        responses={200: MedicalHistorySerializer},
        tags=['User']
    )
    def put(self, request):
        try:
            medical_history = request.user.medical_history
        except MedicalHistory.DoesNotExist:
            medical_history = MedicalHistory.objects.create(user=request.user)
        
        serializer = MedicalHistoryUpdateSerializer(
            medical_history, 
            data=request.data, 
            partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'message': 'Medical history updated successfully',
                'data': MedicalHistorySerializer(medical_history).data
            })
        
        return Response({
            'success': False,
            'message': 'Update failed',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
```

#### 4. URL Configuration (`core_app/urls.py`)

Add to urlpatterns:

```python
path('user/medical-history/', MedicalHistoryView.as_view(), name='medical-history'),
```

#### 5. Import Updates

Add to imports in `core_app/views.py`:
```python
from .serializers import (
    # ... existing imports ...
    MedicalHistorySerializer,
    MedicalHistoryUpdateSerializer,
)
```

Add to imports in `core_app/models.py`:
```python
from django.core.validators import MinValueValidator, MaxValueValidator
```

---

## 📍 FEATURE 2: Nearby Doctor Search (GPS-based)

### Current Status
- ✅ City-based filtering exists
- ❌ No GPS coordinates stored
- ❌ No distance calculation
- ❌ No geolocation support

### Implementation Options

#### **OPTION A: Simple Geolocation (Recommended for MVP)**

Uses latitude/longitude coordinates with distance calculation.

##### 1. Update Doctor Model (`core_app/models.py`)

Add these fields to `DoctorProfile` model:

```python
class DoctorProfile(models.Model):
    # ... existing fields ...
    
    # Geolocation fields (add after pincode)
    latitude = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(-90), MaxValueValidator(90)],
        verbose_name='Latitude',
        help_text='GPS Latitude coordinate'
    )
    longitude = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(-180), MaxValueValidator(180)],
        verbose_name='Longitude',
        help_text='GPS Longitude coordinate'
    )
    
    # ... rest of existing fields ...
```

##### 2. Update Doctor Serializers (`core_app/serializers.py`)

Update `DoctorRegistrationSerializer`:

```python
class DoctorRegistrationSerializer(serializers.ModelSerializer):
    # ... existing fields ...
    
    latitude = serializers.FloatField(required=False, allow_null=True)
    longitude = serializers.FloatField(required=False, allow_null=True)
    
    class Meta:
        model = CustomUser
        fields = [
            'email', 'password', 'password_confirm',
            'first_name', 'last_name', 'phone',
            'qualification', 'experience_years',
            'license_number', 'hospital_name', 'hospital_address',
            'city', 'state', 'pincode', 'latitude', 'longitude',  # Added lat/lng
            'consultation_fee', 'bio'
        ]
    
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
            'latitude': validated_data.pop('latitude', None),  # Added
            'longitude': validated_data.pop('longitude', None),  # Added
            'consultation_fee': validated_data.pop('consultation_fee', 0.00),
            'bio': validated_data.pop('bio', ''),
        }
        
        validated_data.pop('password_confirm')
        user = CustomUser.objects.create_doctor(**validated_data)
        DoctorProfile.objects.create(user=user, **profile_data)
        
        return user
```

Update `DoctorListSerializer`:

```python
class DoctorListSerializer(serializers.ModelSerializer):
    """
    Serializer for listing approved doctors with distance calculation.
    """
    full_name = serializers.SerializerMethodField()
    email = serializers.EmailField(source='user.email', read_only=True)
    phone = serializers.CharField(source='user.phone', read_only=True)
    distance_km = serializers.SerializerMethodField()
    
    class Meta:
        model = DoctorProfile
        fields = [
            'id', 'full_name', 'email', 'phone',
            'qualification', 'experience_years',
            'hospital_name', 'city', 'consultation_fee', 'bio',
            'latitude', 'longitude', 'distance_km'
        ]
    
    def get_full_name(self, obj):
        return obj.user.get_full_name()
    
    def get_distance_km(self, obj):
        """Calculate distance from user's location if provided."""
        request = self.context.get('request')
        if not request:
            return None
        
        user_lat = request.query_params.get('user_lat')
        user_lng = request.query_params.get('user_lng')
        
        if user_lat and user_lng and obj.latitude and obj.longitude:
            from math import radians, sin, cos, sqrt, atan2
            
            # Haversine formula for distance calculation
            R = 6371  # Earth's radius in kilometers
            
            lat1 = radians(float(user_lat))
            lon1 = radians(float(user_lng))
            lat2 = radians(obj.latitude)
            lon2 = radians(obj.longitude)
            
            dlat = lat2 - lat1
            dlon = lon2 - lon1
            
            a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
            c = 2 * atan2(sqrt(a), sqrt(1-a))
            distance = R * c
            
            return round(distance, 2)
        
        return None
```

##### 3. Update Doctor List View (`core_app/views.py`)

Update `ApprovedDoctorListView`:

```python
class ApprovedDoctorListView(generics.ListAPIView):
    """
    API endpoint for listing approved doctors.
    
    Supports filtering by:
    - city: Filter by city name
    - user_lat & user_lng: Calculate distance and sort by proximity
    - max_distance: Maximum distance in kilometers (requires user_lat/lng)
    """
    permission_classes = [IsAuthenticated, IsRegularUser]
    serializer_class = DoctorListSerializer
    
    @swagger_auto_schema(
        operation_description="List all approved doctors with optional location-based filtering",
        manual_parameters=[
            openapi.Parameter(
                'city', openapi.IN_QUERY,
                description="Filter by city",
                type=openapi.TYPE_STRING
            ),
            openapi.Parameter(
                'user_lat', openapi.IN_QUERY,
                description="User's latitude for distance calculation",
                type=openapi.TYPE_NUMBER
            ),
            openapi.Parameter(
                'user_lng', openapi.IN_QUERY,
                description="User's longitude for distance calculation",
                type=openapi.TYPE_NUMBER
            ),
            openapi.Parameter(
                'max_distance', openapi.IN_QUERY,
                description="Maximum distance in kilometers (requires user_lat/lng)",
                type=openapi.TYPE_NUMBER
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
    
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        
        # Get user location parameters
        user_lat = request.query_params.get('user_lat')
        user_lng = request.query_params.get('user_lng')
        max_distance = request.query_params.get('max_distance')
        
        # Serialize with context for distance calculation
        serializer = self.get_serializer(
            queryset, 
            many=True, 
            context={'request': request}
        )
        
        doctors_data = serializer.data
        
        # Filter by max distance if provided
        if user_lat and user_lng and max_distance:
            max_dist = float(max_distance)
            doctors_data = [
                doc for doc in doctors_data 
                if doc['distance_km'] is not None and doc['distance_km'] <= max_dist
            ]
        
        # Sort by distance if location provided
        if user_lat and user_lng:
            doctors_data = sorted(
                doctors_data,
                key=lambda x: x['distance_km'] if x['distance_km'] is not None else float('inf')
            )
        
        return Response({
            'success': True,
            'data': doctors_data
        })
```

##### 4. Database Migration

Run these commands:

```bash
python manage.py makemigrations
python manage.py migrate
```

---

#### **OPTION B: Advanced Geolocation with PostGIS (Production-Ready)**

For production apps with large user bases, use PostGIS for efficient spatial queries.

##### Requirements:
- PostgreSQL database
- PostGIS extension
- django.contrib.gis

##### Implementation:

```python
# settings.py
DATABASES = {
    'default': {
        'ENGINE': 'django.contrib.gis.db.backends.postgis',
        'NAME': 'diapredict_db',
        # ... other settings
    }
}

INSTALLED_APPS = [
    # ...
    'django.contrib.gis',
]

# models.py
from django.contrib.gis.db import models as gis_models
from django.contrib.gis.geos import Point

class DoctorProfile(models.Model):
    # ... existing fields ...
    location = gis_models.PointField(geography=True, null=True, blank=True)
    
    def save(self, *args, **kwargs):
        if self.latitude and self.longitude:
            self.location = Point(self.longitude, self.latitude)
        super().save(*args, **kwargs)

# views.py
from django.contrib.gis.geos import Point
from django.contrib.gis.db.models.functions import Distance

class ApprovedDoctorListView(generics.ListAPIView):
    def get_queryset(self):
        queryset = DoctorProfile.objects.filter(
            approval_status='APPROVED',
            user__is_active=True
        )
        
        user_lat = self.request.query_params.get('user_lat')
        user_lng = self.request.query_params.get('user_lng')
        max_distance = self.request.query_params.get('max_distance')
        
        if user_lat and user_lng:
            user_location = Point(float(user_lng), float(user_lat), srid=4326)
            queryset = queryset.annotate(
                distance=Distance('location', user_location)
            ).order_by('distance')
            
            if max_distance:
                from django.contrib.gis.measure import D
                queryset = queryset.filter(
                    location__distance_lte=(user_location, D(km=float(max_distance)))
                )
        
        return queryset
```

---

## 📱 Frontend Integration

### Medical History - Flutter Implementation

```dart
// Model
class MedicalHistory {
  final int id;
  final bool hasDiabetes;
  final bool hasHypertension;
  final String? currentMedications;
  final String? allergies;
  final String smokingStatus;
  final double? heightCm;
  final double? weightKg;
  final double? bmi;
  
  // ... constructor and fromJson
}

// Service
class UserService {
  Future<ApiResponse<MedicalHistory>> getMedicalHistory() async {
    final response = await _api.get(ApiConfig.medicalHistory);
    // ... parse and return
  }
  
  Future<ApiResponse<MedicalHistory>> updateMedicalHistory(
    Map<String, dynamic> data
  ) async {
    final response = await _api.put(ApiConfig.medicalHistory, data);
    // ... parse and return
  }
}

// Screen
class MedicalHistoryScreen extends StatefulWidget {
  // Form with all medical history fields
  // Save button to update
}
```

### Nearby Doctors - Flutter Implementation

```dart
// Get user location
import 'package:geolocator/geolocator.dart';

Future<Position> getUserLocation() async {
  bool serviceEnabled = await Geolocator.isLocationServiceEnabled();
  if (!serviceEnabled) {
    throw Exception('Location services are disabled');
  }
  
  LocationPermission permission = await Geolocator.checkPermission();
  if (permission == LocationPermission.denied) {
    permission = await Geolocator.requestPermission();
  }
  
  return await Geolocator.getCurrentPosition();
}

// Fetch nearby doctors
Future<List<DoctorProfile>> getNearbyDoctors({
  double? maxDistanceKm,
}) async {
  final position = await getUserLocation();
  
  final url = '${ApiConfig.approvedDoctors}'
      '?user_lat=${position.latitude}'
      '&user_lng=${position.longitude}'
      '${maxDistanceKm != null ? '&max_distance=$maxDistanceKm' : ''}';
  
  final response = await _api.get(url);
  // ... parse and return sorted by distance
}

// UI - Show distance
ListTile(
  title: Text(doctor.fullName),
  subtitle: Text('${doctor.city} • ${doctor.distanceKm} km away'),
  trailing: Text('₹${doctor.consultationFee}'),
)
```

---

## 🔄 Migration Steps

### Step 1: Add Medical History
```bash
# 1. Add MedicalHistory model to models.py
# 2. Add serializers to serializers.py
# 3. Add view to views.py
# 4. Add URL to urls.py
# 5. Run migrations
python manage.py makemigrations
python manage.py migrate
```

### Step 2: Add Geolocation
```bash
# 1. Add latitude/longitude fields to DoctorProfile
# 2. Update serializers
# 3. Update views with distance calculation
# 4. Run migrations
python manage.py makemigrations
python manage.py migrate
```

### Step 3: Update Existing Doctors (Optional)
```python
# Create a management command or admin action to geocode existing addresses
# Use Google Maps Geocoding API or similar service
```

---

## 📊 API Examples

### Medical History

**Get Medical History:**
```
GET /api/user/medical-history/
Authorization: Bearer <token>

Response:
{
  "success": true,
  "data": {
    "id": 1,
    "has_diabetes": false,
    "has_hypertension": true,
    "current_medications": "Lisinopril 10mg daily",
    "allergies": "Penicillin",
    "smoking_status": "former",
    "height_cm": 175.0,
    "weight_kg": 80.0,
    "bmi": 26.12,
    ...
  }
}
```

**Update Medical History:**
```
PUT /api/user/medical-history/
Authorization: Bearer <token>
Content-Type: application/json

{
  "has_diabetes": true,
  "current_medications": "Metformin 500mg twice daily",
  "height_cm": 175.0,
  "weight_kg": 78.0
}
```

### Nearby Doctors

**City-based Search (Current):**
```
GET /api/user/doctors/?city=Mumbai
```

**Location-based Search (New):**
```
GET /api/user/doctors/?user_lat=19.0760&user_lng=72.8777

Response:
{
  "success": true,
  "data": [
    {
      "id": 1,
      "full_name": "Dr. Jane Smith",
      "city": "Mumbai",
      "latitude": 19.0800,
      "longitude": 72.8800,
      "distance_km": 0.52,
      ...
    },
    {
      "id": 2,
      "full_name": "Dr. John Doe",
      "city": "Mumbai",
      "latitude": 19.1000,
      "longitude": 72.9000,
      "distance_km": 3.45,
      ...
    }
  ]
}
```

**Nearby with Distance Filter:**
```
GET /api/user/doctors/?user_lat=19.0760&user_lng=72.8777&max_distance=5

Returns only doctors within 5km, sorted by distance
```

---

## ✅ Recommendation

### For Medical History:
**✅ IMPLEMENT IMMEDIATELY** - This is straightforward and adds significant value.

### For Nearby Doctors:
**Choose based on your needs:**

1. **For MVP/Small Scale**: Use **Option A** (Simple Geolocation)
   - Easy to implement
   - Works with SQLite/MySQL
   - Good for <10,000 doctors
   - Sufficient for most use cases

2. **For Production/Large Scale**: Use **Option B** (PostGIS)
   - Requires PostgreSQL
   - Highly efficient for spatial queries
   - Scalable to millions of records
   - Industry standard for location-based apps

---

## 📝 Updated Synopsis

With these features, you can now accurately state:

✅ **"Medical History Module"** - Tracks comprehensive patient medical records including chronic conditions, medications, allergies, family history, and lifestyle factors.

✅ **"Nearby Doctor Listing"** - GPS-based doctor discovery with distance calculation and proximity filtering.

✅ **"Location-based Search"** - Find doctors within specified radius using real-time geolocation.

---

**Would you like me to implement these features in your codebase now?** 🚀
