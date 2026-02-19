# DiaPredict Frontend Requirements - Complete Backend API Reference

## 📋 Table of Contents
1. [Authentication System](#authentication-system)
2. [User Features](#user-features)
3. [Doctor Features](#doctor-features)
4. [Admin Features](#admin-features)
5. [Data Models & Structures](#data-models--structures)
6. [API Endpoints Reference](#api-endpoints-reference)

---

## 🔐 Authentication System

### Base URL
- **API Base**: `/api/`
- **Admin API Base**: `/api/admin/`

### Authentication Method
- **Type**: JWT (JSON Web Tokens)
- **Header Format**: `Authorization: Bearer <access_token>`

### 1. User Registration
**Endpoint**: `POST /api/auth/register/`

**Request Body**:
```json
{
  "email": "user@example.com",
  "password": "SecurePassword123!",
  "password_confirm": "SecurePassword123!",
  "first_name": "John",
  "last_name": "Doe",
  "phone": "1234567890"
}
```

**Response (201 Created)**:
```json
{
  "success": true,
  "message": "User registered successfully",
  "data": {
    "user": {
      "id": 1,
      "email": "user@example.com",
      "first_name": "John",
      "last_name": "Doe",
      "full_name": "John Doe",
      "phone": "1234567890",
      "role": "USER",
      "is_active": true,
      "date_joined": "2026-02-05T20:00:00Z"
    },
    "tokens": {
      "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
      "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
    }
  }
}
```

### 2. Doctor Registration
**Endpoint**: `POST /api/auth/register/doctor/`

**Request Body**:
```json
{
  "email": "doctor@example.com",
  "password": "SecurePassword123!",
  "password_confirm": "SecurePassword123!",
  "first_name": "Jane",
  "last_name": "Smith",
  "phone": "9876543210",
  "qualification": "MD, Endocrinology",
  "experience_years": 10,
  "license_number": "MED123456",
  "hospital_name": "City Hospital",
  "hospital_address": "123 Main Street",
  "city": "Mumbai",
  "state": "Maharashtra",
  "pincode": "400001",
  "consultation_fee": 500.00,
  "bio": "Experienced diabetologist with 10 years of practice"
}
```

**Response (201 Created)**:
```json
{
  "success": true,
  "message": "Doctor registration submitted. Pending admin approval.",
  "data": {
    "email": "doctor@example.com",
    "status": "pending_approval"
  }
}
```

**Note**: Doctor accounts are **inactive** until approved by admin. They cannot login until approved.

### 3. Login
**Endpoint**: `POST /api/auth/login/`

**Request Body**:
```json
{
  "email": "user@example.com",
  "password": "SecurePassword123!"
}
```

**Response (200 OK)**:
```json
{
  "success": true,
  "message": "Login successful",
  "data": {
    "user": {
      "id": 1,
      "email": "user@example.com",
      "first_name": "John",
      "last_name": "Doe",
      "full_name": "John Doe",
      "phone": "1234567890",
      "role": "USER",
      "is_active": true,
      "date_joined": "2026-02-05T20:00:00Z"
    },
    "tokens": {
      "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
      "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
    }
  }
}
```

**Error Response (401 Unauthorized)** - Doctor Pending Approval:
```json
{
  "success": false,
  "message": "Login failed",
  "errors": {
    "non_field_errors": ["Your doctor account is pending approval."]
  }
}
```

### 4. Token Refresh
**Endpoint**: `POST /api/auth/token/refresh/`

**Request Body**:
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Response**:
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

---

## 👤 User Features

### 1. User Profile Management

#### Get User Profile
**Endpoint**: `GET /api/user/profile/`  
**Auth Required**: Yes (USER role)

**Response**:
```json
{
  "success": true,
  "data": {
    "id": 1,
    "user": {
      "id": 1,
      "email": "user@example.com",
      "first_name": "John",
      "last_name": "Doe",
      "full_name": "John Doe",
      "phone": "1234567890",
      "role": "USER",
      "is_active": true,
      "date_joined": "2026-02-05T20:00:00Z"
    },
    "date_of_birth": "1990-01-15",
    "gender": "M",
    "address": "123 Street Name",
    "city": "Mumbai",
    "state": "Maharashtra",
    "pincode": "400001",
    "emergency_contact": "9999999999",
    "blood_group": "O+",
    "created_at": "2026-02-05T20:00:00Z",
    "updated_at": "2026-02-05T20:00:00Z"
  }
}
```

#### Update User Profile
**Endpoint**: `PUT /api/user/profile/`  
**Auth Required**: Yes (USER role)

**Request Body** (all fields optional):
```json
{
  "date_of_birth": "1990-01-15",
  "gender": "M",
  "address": "123 Street Name",
  "city": "Mumbai",
  "state": "Maharashtra",
  "pincode": "400001",
  "emergency_contact": "9999999999",
  "blood_group": "O+"
}
```

**Gender Choices**: `"M"` (Male), `"F"` (Female), `"O"` (Other)

### 2. Browse Approved Doctors

**Endpoint**: `GET /api/user/doctors/`  
**Auth Required**: Yes (USER role)

**Query Parameters**:
- `city` (optional): Filter doctors by city

**Example**: `GET /api/user/doctors/?city=Mumbai`

**Response**:
```json
[
  {
    "id": 1,
    "full_name": "Dr. Jane Smith",
    "email": "doctor@example.com",
    "phone": "9876543210",
    "qualification": "MD, Endocrinology",
    "experience_years": 10,
    "hospital_name": "City Hospital",
    "city": "Mumbai",
    "consultation_fee": "500.00",
    "bio": "Experienced diabetologist with 10 years of practice"
  }
]
```

### 3. View Doctor's Available Time Slots

**Endpoint**: `GET /api/user/doctors/{doctor_id}/slots/`  
**Auth Required**: Yes (USER role)

**Query Parameters**:
- `date` (optional): Filter by specific date (format: YYYY-MM-DD)

**Example**: `GET /api/user/doctors/1/slots/?date=2026-02-10`

**Response**:
```json
{
  "success": true,
  "data": {
    "doctor": {
      "id": 1,
      "full_name": "Dr. Jane Smith",
      "email": "doctor@example.com",
      "phone": "9876543210",
      "qualification": "MD, Endocrinology",
      "experience_years": 10,
      "hospital_name": "City Hospital",
      "city": "Mumbai",
      "consultation_fee": "500.00",
      "bio": "Experienced diabetologist"
    },
    "time_slots": [
      {
        "id": 1,
        "doctor": 1,
        "doctor_name": "Dr. Jane Smith",
        "date": "2026-02-10",
        "start_time": "09:00:00",
        "end_time": "09:30:00",
        "status": "AVAILABLE",
        "status_display": "Available"
      },
      {
        "id": 2,
        "doctor": 1,
        "doctor_name": "Dr. Jane Smith",
        "date": "2026-02-10",
        "start_time": "09:30:00",
        "end_time": "10:00:00",
        "status": "AVAILABLE",
        "status_display": "Available"
      }
    ]
  }
}
```

**Time Slot Status Values**:
- `"AVAILABLE"` - Can be booked
- `"BOOKED"` - Already booked
- `"BLOCKED"` - Blocked by doctor

### 4. Appointment Management

#### Get User's Appointments
**Endpoint**: `GET /api/user/appointments/`  
**Auth Required**: Yes (USER role)

**Query Parameters**:
- `status` (optional): Filter by status (PENDING, CONFIRMED, CANCELLED, COMPLETED, NO_SHOW)

**Response**:
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "patient": 1,
      "patient_name": "John Doe",
      "doctor": 1,
      "doctor_name": "Dr. Jane Smith",
      "date": "2026-02-10",
      "start_time": "09:00",
      "end_time": "09:30",
      "time_slot": 1,
      "status": "PENDING",
      "status_display": "Pending",
      "reason": "Regular checkup",
      "notes": "",
      "cancellation_reason": "",
      "booked_at": "2026-02-05T20:00:00Z"
    }
  ]
}
```

**Appointment Status Values**:
- `"PENDING"` - Waiting for doctor confirmation
- `"CONFIRMED"` - Doctor confirmed
- `"CANCELLED"` - Cancelled by user or doctor
- `"COMPLETED"` - Appointment completed
- `"NO_SHOW"` - Patient didn't show up

#### Book New Appointment
**Endpoint**: `POST /api/user/appointments/`  
**Auth Required**: Yes (USER role)

**Request Body**:
```json
{
  "doctor": 1,
  "time_slot": 1,
  "reason": "Regular checkup for diabetes management",
  "notes": "Experiencing high blood sugar levels"
}
```

**Response (201 Created)**:
```json
{
  "success": true,
  "message": "Appointment booked successfully",
  "data": {
    "id": 1,
    "patient": 1,
    "patient_name": "John Doe",
    "doctor": 1,
    "doctor_name": "Dr. Jane Smith",
    "date": "2026-02-10",
    "start_time": "09:00",
    "end_time": "09:30",
    "time_slot": 1,
    "status": "PENDING",
    "status_display": "Pending",
    "reason": "Regular checkup for diabetes management",
    "notes": "Experiencing high blood sugar levels",
    "cancellation_reason": "",
    "booked_at": "2026-02-05T20:00:00Z"
  }
}
```

#### Get Appointment Details
**Endpoint**: `GET /api/user/appointments/{appointment_id}/`  
**Auth Required**: Yes (USER role)

#### Cancel Appointment
**Endpoint**: `DELETE /api/user/appointments/{appointment_id}/`  
**Auth Required**: Yes (USER role)

**Request Body** (optional):
```json
{
  "cancellation_reason": "Unable to attend due to emergency"
}
```

**Response**:
```json
{
  "success": true,
  "message": "Appointment cancelled successfully",
  "data": {
    "id": 1,
    "status": "CANCELLED",
    "cancellation_reason": "Unable to attend due to emergency"
  }
}
```

### 5. Diabetes Prediction (Standard Model)

**Endpoint**: `POST /api/user/predict/`  
**Auth Required**: Yes (USER role)

**Request Body**:
```json
{
  "pregnancies": 2,
  "glucose": 120.5,
  "blood_pressure": 80.0,
  "skin_thickness": 25.0,
  "insulin": 100.0,
  "bmi": 28.5,
  "diabetes_pedigree_function": 0.5,
  "age": 35
}
```

**Field Descriptions**:
- `pregnancies`: Number of pregnancies (integer, min: 0)
- `glucose`: Glucose level in mg/dL (float, min: 0)
- `blood_pressure`: Blood pressure in mm Hg (float, min: 0)
- `skin_thickness`: Skin thickness in mm (float, min: 0)
- `insulin`: Insulin level in mu U/ml (float, min: 0)
- `bmi`: Body Mass Index (float, min: 0)
- `diabetes_pedigree_function`: Diabetes pedigree function value (float, min: 0)
- `age`: Age in years (integer, min: 1)

**Response**:
```json
{
  "success": true,
  "message": "Prediction completed successfully",
  "data": {
    "id": 1,
    "pregnancies": 2,
    "glucose": 120.5,
    "blood_pressure": 80.0,
    "skin_thickness": 25.0,
    "insulin": 100.0,
    "bmi": 28.5,
    "diabetes_pedigree_function": 0.5,
    "age": 35,
    "prediction_result": false,
    "prediction_label": "Non-Diabetic",
    "probability_score": 0.35,
    "risk_level": "MEDIUM",
    "risk_level_display": "Medium Risk",
    "created_at": "2026-02-05T20:00:00Z"
  }
}
```

**Risk Level Values**:
- `"LOW"` - Low Risk
- `"MEDIUM"` - Medium Risk
- `"HIGH"` - High Risk

### 6. Diabetes Prediction (XGBoost Model)

**Endpoint**: `POST /api/user/predict/xgboost/`  
**Auth Required**: Yes (USER role)

**Request Body**:
```json
{
  "gender": "Male",
  "age": 45.0,
  "hypertension": 1,
  "heart_disease": 0,
  "smoking_history": "former",
  "bmi": 28.5,
  "hba1c_level": 6.5,
  "blood_glucose_level": 140.0
}
```

**Field Descriptions & Choices**:
- `gender`: Gender - Choices: `"Male"`, `"Female"`, `"Other"`
- `age`: Age in years (float, 0-120)
- `hypertension`: Hypertension status - `0` (No) or `1` (Yes)
- `heart_disease`: Heart disease status - `0` (No) or `1` (Yes)
- `smoking_history`: Smoking history - Choices: `"never"`, `"former"`, `"current"`, `"ever"`, `"not current"`, `"No Info"`
- `bmi`: Body Mass Index (float, 0-100)
- `hba1c_level`: HbA1c level (float, 0-20)
- `blood_glucose_level`: Blood glucose level (float, 0-500)

**Response**:
```json
{
  "success": true,
  "message": "Prediction completed successfully",
  "data": {
    "id": 1,
    "gender": "Male",
    "age": 45.0,
    "hypertension": true,
    "heart_disease": false,
    "smoking_history": "former",
    "bmi": 28.5,
    "hba1c_level": 6.5,
    "blood_glucose_level": 140.0,
    "prediction_result": true,
    "prediction_label": "Diabetic",
    "probability_score": 0.75,
    "risk_level": "HIGH",
    "risk_level_display": "High Risk",
    "created_at": "2026-02-05T20:00:00Z"
  }
}
```

### 7. Feedback Management

#### Submit Feedback
**Endpoint**: `POST /api/user/feedback/`  
**Auth Required**: Yes (USER role)

**Request Body**:
```json
{
  "appointment": 1,
  "rating": 5,
  "comment": "Excellent consultation, very helpful doctor"
}
```

**Validation**:
- Can only submit feedback for **COMPLETED** appointments
- Rating must be between 1-5
- Cannot submit feedback twice for the same appointment

**Response**:
```json
{
  "success": true,
  "message": "Feedback submitted successfully",
  "data": {
    "id": 1,
    "appointment": 1,
    "user_name": "John Doe",
    "rating": 5,
    "comment": "Excellent consultation, very helpful doctor",
    "created_at": "2026-02-05T20:00:00Z"
  }
}
```

#### Get User's Feedback
**Endpoint**: `GET /api/user/feedback/`  
**Auth Required**: Yes (USER role)

---

## 👨‍⚕️ Doctor Features

### 1. Doctor Profile Management

#### Get Doctor Profile
**Endpoint**: `GET /api/doctor/profile/`  
**Auth Required**: Yes (DOCTOR role, must be APPROVED)

**Response**:
```json
{
  "success": true,
  "data": {
    "id": 1,
    "user": {
      "id": 2,
      "email": "doctor@example.com",
      "first_name": "Jane",
      "last_name": "Smith",
      "full_name": "Dr. Jane Smith",
      "phone": "9876543210",
      "role": "DOCTOR",
      "is_active": true,
      "date_joined": "2026-02-05T20:00:00Z"
    },
    "qualification": "MD, Endocrinology",
    "experience_years": 10,
    "license_number": "MED123456",
    "hospital_name": "City Hospital",
    "hospital_address": "123 Main Street",
    "city": "Mumbai",
    "state": "Maharashtra",
    "pincode": "400001",
    "consultation_fee": "500.00",
    "bio": "Experienced diabetologist with 10 years of practice",
    "approval_status": "APPROVED",
    "approval_status_display": "Approved",
    "approval_date": "2026-02-05T20:00:00Z",
    "created_at": "2026-02-05T20:00:00Z"
  }
}
```

**Approval Status Values**:
- `"PENDING"` - Waiting for admin approval
- `"APPROVED"` - Approved by admin
- `"REJECTED"` - Rejected by admin

#### Update Doctor Profile
**Endpoint**: `PUT /api/doctor/profile/`  
**Auth Required**: Yes (DOCTOR role, must be APPROVED)

**Request Body** (all fields optional):
```json
{
  "hospital_name": "New Hospital Name",
  "hospital_address": "New Address",
  "city": "Delhi",
  "state": "Delhi",
  "pincode": "110001",
  "consultation_fee": 600.00,
  "bio": "Updated bio"
}
```

**Note**: Cannot update qualification, experience, or license number after registration.

### 2. Availability Management

#### Get Doctor's Availability
**Endpoint**: `GET /api/doctor/availability/`  
**Auth Required**: Yes (DOCTOR role, must be APPROVED)

**Response**:
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "day_of_week": 0,
      "day_display": "Monday",
      "start_time": "09:00:00",
      "end_time": "17:00:00",
      "is_available": true
    },
    {
      "id": 2,
      "day_of_week": 1,
      "day_display": "Tuesday",
      "start_time": "09:00:00",
      "end_time": "17:00:00",
      "is_available": true
    }
  ]
}
```

**Day of Week Values**:
- `0` - Monday
- `1` - Tuesday
- `2` - Wednesday
- `3` - Thursday
- `4` - Friday
- `5` - Saturday
- `6` - Sunday

#### Set/Update Availability
**Endpoint**: `POST /api/doctor/availability/`  
**Auth Required**: Yes (DOCTOR role, must be APPROVED)

**Request Body**:
```json
{
  "day_of_week": 0,
  "start_time": "09:00:00",
  "end_time": "17:00:00",
  "is_available": true
}
```

**Note**: If availability for the day already exists, it will be updated. Otherwise, it will be created.

### 3. Time Slot Management

#### Get Doctor's Time Slots
**Endpoint**: `GET /api/doctor/timeslots/`  
**Auth Required**: Yes (DOCTOR role, must be APPROVED)

**Query Parameters**:
- `date` (optional): Filter by date (YYYY-MM-DD)
- `status` (optional): Filter by status (AVAILABLE, BOOKED, BLOCKED)

**Response**:
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "doctor": 1,
      "doctor_name": "Dr. Jane Smith",
      "date": "2026-02-10",
      "start_time": "09:00:00",
      "end_time": "09:30:00",
      "status": "AVAILABLE",
      "status_display": "Available"
    },
    {
      "id": 2,
      "doctor": 1,
      "doctor_name": "Dr. Jane Smith",
      "date": "2026-02-10",
      "start_time": "09:30:00",
      "end_time": "10:00:00",
      "status": "BOOKED",
      "status_display": "Booked"
    }
  ]
}
```

#### Create Time Slot
**Endpoint**: `POST /api/doctor/timeslots/`  
**Auth Required**: Yes (DOCTOR role, must be APPROVED)

**Request Body**:
```json
{
  "date": "2026-02-10",
  "start_time": "09:00:00",
  "end_time": "09:30:00"
}
```

**Response**:
```json
{
  "success": true,
  "message": "Time slot created successfully",
  "data": {
    "id": 1,
    "doctor": 1,
    "doctor_name": "Dr. Jane Smith",
    "date": "2026-02-10",
    "start_time": "09:00:00",
    "end_time": "09:30:00",
    "status": "AVAILABLE",
    "status_display": "Available"
  }
}
```

#### Delete Time Slot
**Endpoint**: `DELETE /api/doctor/timeslots/{slot_id}/`  
**Auth Required**: Yes (DOCTOR role, must be APPROVED)

**Note**: Cannot delete BOOKED time slots (to prevent removing appointments).

### 4. Appointment Management

#### Get Doctor's Appointments
**Endpoint**: `GET /api/doctor/appointments/`  
**Auth Required**: Yes (DOCTOR role, must be APPROVED)

**Query Parameters**:
- `status` (optional): Filter by status
- `date` (optional): Filter by date (YYYY-MM-DD)

**Response**:
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "patient": 1,
      "patient_name": "John Doe",
      "doctor": 1,
      "doctor_name": "Dr. Jane Smith",
      "date": "2026-02-10",
      "start_time": "09:00",
      "end_time": "09:30",
      "time_slot": 1,
      "status": "PENDING",
      "status_display": "Pending",
      "reason": "Regular checkup",
      "notes": "",
      "cancellation_reason": "",
      "booked_at": "2026-02-05T20:00:00Z"
    }
  ]
}
```

#### Update Appointment Status
**Endpoint**: `PATCH /api/doctor/appointments/{appointment_id}/`  
**Auth Required**: Yes (DOCTOR role, must be APPROVED)

**Request Body**:
```json
{
  "status": "CONFIRMED",
  "notes": "Patient should bring previous medical reports"
}
```

**Allowed Status Transitions**:
- `PENDING` → `CONFIRMED`, `CANCELLED`
- `CONFIRMED` → `COMPLETED`, `CANCELLED`, `NO_SHOW`

### 5. View Feedback
**Endpoint**: `GET /api/doctor/feedback/`  
**Auth Required**: Yes (DOCTOR role, must be APPROVED)

**Response**: List of feedback for doctor's completed appointments

---

## 🔧 Admin Features

### 1. Admin Login
**Endpoint**: `POST /api/admin/login/`  
**Auth Required**: No

**Request Body**:
```json
{
  "email": "admin@example.com",
  "password": "AdminPassword123!"
}
```

**Response**: Same as regular login, but user role will be `"ADMIN"`

### 2. Dashboard Statistics
**Endpoint**: `GET /api/admin/api/dashboard/`  
**Auth Required**: Yes (ADMIN role)

**Response**:
```json
{
  "success": true,
  "data": {
    "total_users": 150,
    "total_doctors": 25,
    "pending_doctors": 5,
    "approved_doctors": 18,
    "rejected_doctors": 2,
    "total_appointments": 500,
    "pending_appointments": 20,
    "completed_appointments": 450,
    "total_predictions": 1000
  }
}
```

### 3. User Management

#### List All Users
**Endpoint**: `GET /api/admin/api/users/`  
**Auth Required**: Yes (ADMIN role)

**Response**:
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "email": "user@example.com",
      "first_name": "John",
      "last_name": "Doe",
      "full_name": "John Doe",
      "phone": "1234567890",
      "role": "USER",
      "is_active": true,
      "date_joined": "2026-02-05T20:00:00Z"
    }
  ]
}
```

#### Get User Details
**Endpoint**: `GET /api/admin/api/users/{user_id}/`  
**Auth Required**: Yes (ADMIN role)

#### Update User Status
**Endpoint**: `PATCH /api/admin/api/users/{user_id}/`  
**Auth Required**: Yes (ADMIN role)

**Request Body**:
```json
{
  "is_active": false
}
```

### 4. Doctor Approval Management

#### Get Pending Doctors
**Endpoint**: `GET /api/admin/api/doctors/pending/`  
**Auth Required**: Yes (ADMIN role)

**Response**:
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "user": {
        "id": 2,
        "email": "doctor@example.com",
        "first_name": "Jane",
        "last_name": "Smith",
        "full_name": "Dr. Jane Smith",
        "phone": "9876543210",
        "role": "DOCTOR",
        "is_active": false,
        "date_joined": "2026-02-05T20:00:00Z"
      },
      "qualification": "MD, Endocrinology",
      "experience_years": 10,
      "license_number": "MED123456",
      "hospital_name": "City Hospital",
      "hospital_address": "123 Main Street",
      "city": "Mumbai",
      "state": "Maharashtra",
      "pincode": "400001",
      "consultation_fee": "500.00",
      "bio": "Experienced diabetologist",
      "created_at": "2026-02-05T20:00:00Z"
    }
  ]
}
```

#### Get Approved Doctors
**Endpoint**: `GET /api/admin/api/doctors/approved/`  
**Auth Required**: Yes (ADMIN role)

#### Get Rejected Doctors
**Endpoint**: `GET /api/admin/api/doctors/rejected/`  
**Auth Required**: Yes (ADMIN role)

#### Approve Doctor
**Endpoint**: `POST /api/admin/api/doctors/{doctor_id}/approve/`  
**Auth Required**: Yes (ADMIN role)

**Response**:
```json
{
  "success": true,
  "message": "Doctor approved successfully",
  "data": {
    "id": 1,
    "approval_status": "APPROVED",
    "approval_date": "2026-02-05T20:00:00Z"
  }
}
```

**Note**: This also activates the doctor's user account, allowing them to login.

#### Reject Doctor
**Endpoint**: `POST /api/admin/api/doctors/{doctor_id}/reject/`  
**Auth Required**: Yes (ADMIN role)

**Request Body**:
```json
{
  "rejection_reason": "Invalid medical license number"
}
```

**Response**:
```json
{
  "success": true,
  "message": "Doctor rejected",
  "data": {
    "id": 1,
    "approval_status": "REJECTED",
    "rejection_reason": "Invalid medical license number"
  }
}
```

### 5. View All Appointments
**Endpoint**: `GET /api/admin/api/appointments/`  
**Auth Required**: Yes (ADMIN role)

**Response**:
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "user": 1,
      "user_name": "John Doe",
      "user_email": "user@example.com",
      "doctor": 1,
      "doctor_name": "Dr. Jane Smith",
      "doctor_email": "doctor@example.com",
      "appointment_date": "2026-02-10",
      "appointment_time": "09:00:00",
      "status": "PENDING",
      "status_display": "Pending",
      "reason": "Regular checkup",
      "booked_at": "2026-02-05T20:00:00Z"
    }
  ]
}
```

---

## 📊 Data Models & Structures

### User Roles
```typescript
type UserRole = "USER" | "DOCTOR" | "ADMIN";
```

### Gender
```typescript
type Gender = "M" | "F" | "O";  // Male, Female, Other
```

### Appointment Status
```typescript
type AppointmentStatus = 
  | "PENDING"     // Waiting for doctor confirmation
  | "CONFIRMED"   // Doctor confirmed
  | "CANCELLED"   // Cancelled by user or doctor
  | "COMPLETED"   // Appointment completed
  | "NO_SHOW";    // Patient didn't show up
```

### Time Slot Status
```typescript
type TimeSlotStatus = 
  | "AVAILABLE"   // Can be booked
  | "BOOKED"      // Already booked
  | "BLOCKED";    // Blocked by doctor
```

### Doctor Approval Status
```typescript
type ApprovalStatus = 
  | "PENDING"     // Waiting for admin approval
  | "APPROVED"    // Approved by admin
  | "REJECTED";   // Rejected by admin
```

### Risk Level
```typescript
type RiskLevel = 
  | "LOW"         // Low Risk
  | "MEDIUM"      // Medium Risk
  | "HIGH";       // High Risk
```

### Smoking History (XGBoost)
```typescript
type SmokingHistory = 
  | "never"
  | "former"
  | "current"
  | "ever"
  | "not current"
  | "No Info";
```

---

## 🔗 API Endpoints Reference

### Authentication Endpoints
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/auth/register/` | User registration | No |
| POST | `/api/auth/register/doctor/` | Doctor registration | No |
| POST | `/api/auth/login/` | Login | No |
| POST | `/api/auth/token/refresh/` | Refresh access token | No |

### User Endpoints
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/user/profile/` | Get user profile | Yes (USER) |
| PUT | `/api/user/profile/` | Update user profile | Yes (USER) |
| GET | `/api/user/doctors/` | List approved doctors | Yes (USER) |
| GET | `/api/user/doctors/{id}/slots/` | Get doctor's time slots | Yes (USER) |
| GET | `/api/user/appointments/` | List user's appointments | Yes (USER) |
| POST | `/api/user/appointments/` | Book appointment | Yes (USER) |
| GET | `/api/user/appointments/{id}/` | Get appointment details | Yes (USER) |
| DELETE | `/api/user/appointments/{id}/` | Cancel appointment | Yes (USER) |
| POST | `/api/user/feedback/` | Submit feedback | Yes (USER) |
| GET | `/api/user/feedback/` | Get user's feedback | Yes (USER) |
| POST | `/api/user/predict/` | Diabetes prediction (standard) | Yes (USER) |
| POST | `/api/user/predict/xgboost/` | Diabetes prediction (XGBoost) | Yes (USER) |

### Doctor Endpoints
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/doctor/profile/` | Get doctor profile | Yes (DOCTOR, APPROVED) |
| PUT | `/api/doctor/profile/` | Update doctor profile | Yes (DOCTOR, APPROVED) |
| GET | `/api/doctor/availability/` | Get availability schedule | Yes (DOCTOR, APPROVED) |
| POST | `/api/doctor/availability/` | Set/update availability | Yes (DOCTOR, APPROVED) |
| GET | `/api/doctor/timeslots/` | Get time slots | Yes (DOCTOR, APPROVED) |
| POST | `/api/doctor/timeslots/` | Create time slot | Yes (DOCTOR, APPROVED) |
| DELETE | `/api/doctor/timeslots/{id}/` | Delete time slot | Yes (DOCTOR, APPROVED) |
| GET | `/api/doctor/appointments/` | Get doctor's appointments | Yes (DOCTOR, APPROVED) |
| PATCH | `/api/doctor/appointments/{id}/` | Update appointment status | Yes (DOCTOR, APPROVED) |
| GET | `/api/doctor/feedback/` | View feedback | Yes (DOCTOR, APPROVED) |

### Admin Endpoints
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/admin/login/` | Admin login | No |
| GET | `/api/admin/api/dashboard/` | Dashboard statistics | Yes (ADMIN) |
| GET | `/api/admin/api/users/` | List all users | Yes (ADMIN) |
| GET | `/api/admin/api/users/{id}/` | Get user details | Yes (ADMIN) |
| PATCH | `/api/admin/api/users/{id}/` | Update user status | Yes (ADMIN) |
| GET | `/api/admin/api/doctors/pending/` | List pending doctors | Yes (ADMIN) |
| GET | `/api/admin/api/doctors/approved/` | List approved doctors | Yes (ADMIN) |
| GET | `/api/admin/api/doctors/rejected/` | List rejected doctors | Yes (ADMIN) |
| POST | `/api/admin/api/doctors/{id}/approve/` | Approve doctor | Yes (ADMIN) |
| POST | `/api/admin/api/doctors/{id}/reject/` | Reject doctor | Yes (ADMIN) |
| GET | `/api/admin/api/appointments/` | List all appointments | Yes (ADMIN) |

---

## 🎯 Key Implementation Notes

### 1. Authentication Flow
- Store JWT tokens securely (localStorage/sessionStorage)
- Include `Authorization: Bearer <token>` header in all authenticated requests
- Implement token refresh logic before token expiration
- Handle 401 errors by redirecting to login

### 2. Role-Based Access Control
- Check user role after login to determine which features to show
- USER role: Can book appointments, get predictions
- DOCTOR role: Can manage appointments, time slots (only if APPROVED)
- ADMIN role: Can manage users, approve doctors, view all data

### 3. Doctor Registration Flow
1. Doctor registers → Account created with `is_active=false`
2. Doctor cannot login until approved
3. Admin approves → `is_active=true`, `approval_status=APPROVED`
4. Doctor can now login and access doctor features

### 4. Appointment Booking Flow
1. User browses approved doctors
2. User views doctor's available time slots
3. User selects a time slot and books appointment
4. Time slot status changes from AVAILABLE to BOOKED
5. Appointment created with status PENDING
6. Doctor can confirm/cancel appointment
7. After completion, user can submit feedback

### 5. Error Handling
All API responses follow this structure:
```json
{
  "success": true/false,
  "message": "Human-readable message",
  "data": {},  // Present on success
  "errors": {} // Present on failure
}
```

### 6. Date/Time Formats
- **Dates**: `YYYY-MM-DD` (e.g., "2026-02-10")
- **Times**: `HH:MM:SS` (e.g., "09:00:00")
- **DateTimes**: ISO 8601 format (e.g., "2026-02-05T20:00:00Z")

### 7. Validation Rules
- Email must be unique
- Doctor license number must be unique
- Passwords must pass Django's password validation
- Rating must be 1-5
- Time slot end_time must be after start_time
- Cannot book BOOKED or BLOCKED time slots
- Cannot delete BOOKED time slots
- Feedback only for COMPLETED appointments

---

## 📱 Recommended Frontend Pages/Screens

### For Users (USER Role)
1. **Registration/Login Page**
2. **User Dashboard** - Overview of appointments, predictions
3. **Profile Page** - View/edit profile
4. **Doctor Listing** - Browse approved doctors with filters
5. **Doctor Details** - View doctor info and available slots
6. **Book Appointment** - Select time slot and book
7. **My Appointments** - View/cancel appointments
8. **Diabetes Prediction** - Form for both prediction models
9. **Prediction History** - View past predictions
10. **Feedback** - Submit feedback for completed appointments

### For Doctors (DOCTOR Role)
1. **Doctor Registration Page**
2. **Doctor Dashboard** - Overview of appointments, schedule
3. **Profile Management** - View/edit profile
4. **Availability Management** - Set weekly availability
5. **Time Slot Management** - Create/delete specific time slots
6. **Appointments** - View and manage appointments
7. **Feedback** - View patient feedback

### For Admins (ADMIN Role)
1. **Admin Login Page**
2. **Admin Dashboard** - Statistics overview
3. **User Management** - List/manage users
4. **Doctor Approvals** - Pending/approved/rejected doctors
5. **Appointments Overview** - View all appointments
6. **System Analytics** - Predictions, usage stats

---

## 🚀 Getting Started Checklist

- [ ] Set up authentication system with JWT
- [ ] Implement role-based routing
- [ ] Create user registration and login forms
- [ ] Create doctor registration form
- [ ] Implement user profile management
- [ ] Build doctor listing and filtering
- [ ] Implement appointment booking flow
- [ ] Create prediction forms (both models)
- [ ] Build doctor dashboard with appointment management
- [ ] Create admin panel for approvals
- [ ] Implement feedback system
- [ ] Add error handling and validation
- [ ] Test all user flows end-to-end

---

## 📞 Support

For backend API documentation, visit:
- **Swagger UI**: `http://localhost:8000/swagger/`
- **ReDoc**: `http://localhost:8000/redoc/`

---

**Last Updated**: February 5, 2026
**Backend Version**: Django 4.x with Django REST Framework
