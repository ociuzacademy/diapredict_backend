# DiaPredict - Intelligent Diabetes Risk Analysis Platform

A Django-based REST API backend for diabetes risk prediction with role-based access control, JWT authentication, and comprehensive doctor-patient management system.

## 🚀 Features

- **User Management**: Registration, authentication, and profile management
- **Doctor Management**: Doctor registration with admin approval workflow
- **Appointment System**: Book, manage, and track appointments
- **Feedback System**: Users can rate and review doctors
- **Medical History**: Track user's medical conditions
- **Diabetes Prediction**: Submit health parameters and get risk analysis
- **Admin Dashboard**: Complete platform oversight and management

## 🛠️ Tech Stack

- **Framework**: Django 4.2 + Django REST Framework
- **Authentication**: JWT (SimpleJWT)
- **Database**: MySQL (via XAMPP with PyMySQL)
- **Documentation**: Swagger/OpenAPI (drf-yasg)

## 📋 Prerequisites

- Python 3.10+
- XAMPP with MySQL running on port 3308
- pip (Python package manager)

## ⚙️ Installation & Setup

### 1. Create Virtual Environment

```bash
cd c:\Users\nameed\Documents\dia_predict
python -m venv venv
venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Create MySQL Database

Open XAMPP MySQL shell or phpMyAdmin and run:

```sql
CREATE DATABASE diapredict_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 4. Run Migrations

```bash
python manage.py makemigrations core_app
python manage.py migrate
```

### 5. Create Superuser (Admin)

```bash
python manage.py createsuperuser
```

Enter email, first name, last name, and password when prompted.

### 6. Run Development Server

```bash
python manage.py runserver
```

## 📚 API Documentation

Once the server is running, access:

- **Swagger UI**: http://127.0.0.1:8000/swagger/
- **ReDoc**: http://127.0.0.1:8000/redoc/
- **Django Admin**: http://127.0.0.1:8000/admin/

## 🔑 API Endpoints Overview

### Authentication
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/auth/register/` | POST | Register new user |
| `/api/auth/register/doctor/` | POST | Register as doctor |
| `/api/auth/login/` | POST | Login (get JWT tokens) |
| `/api/auth/token/refresh/` | POST | Refresh access token |

### User APIs
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/user/profile/` | GET/PUT | View/update profile |
| `/api/user/doctors/` | GET | List approved doctors |
| `/api/user/doctors/{id}/slots/` | GET | View doctor's time slots |
| `/api/user/appointments/` | GET/POST | List/book appointments |
| `/api/user/feedback/` | POST | Submit feedback |
| `/api/user/medical-history/` | GET/POST | Manage medical history |
| `/api/user/predict/` | GET/POST | Diabetes prediction |

### Doctor APIs
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/doctor/profile/` | GET/PUT | View/update profile |
| `/api/doctor/availability/` | GET/POST | Manage availability |
| `/api/doctor/timeslots/` | GET/POST | Manage time slots |
| `/api/doctor/appointments/` | GET | View appointments |
| `/api/doctor/feedback/` | GET | View received feedback |

### Admin APIs
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/admin/login/` | POST | Admin login |
| `/api/admin/dashboard/` | GET | Dashboard statistics |
| `/api/admin/users/` | GET | List all users |
| `/api/admin/doctors/pending/` | GET | Pending registrations |
| `/api/admin/doctors/{id}/approve/` | POST | Approve doctor |
| `/api/admin/doctors/{id}/reject/` | POST | Reject doctor |
| `/api/admin/appointments/` | GET | List all appointments |

## 🔐 Authentication

All protected endpoints require JWT Bearer token:

```
Authorization: Bearer <access_token>
```

### Get Tokens

```bash
POST /api/auth/login/
{
    "email": "user@example.com",
    "password": "yourpassword"
}
```

Response:
```json
{
    "success": true,
    "data": {
        "user": {...},
        "tokens": {
            "access": "eyJ...",
            "refresh": "eyJ..."
        }
    }
}
```

## 👥 User Roles

| Role | Description |
|------|-------------|
| **ADMIN** | Platform administrators with full access |
| **DOCTOR** | Healthcare professionals (require approval) |
| **USER** | Regular platform users |

## 🏥 Doctor Approval Workflow

1. Doctor registers via `/api/auth/register/doctor/`
2. Account is created but **inactive** (pending approval)
3. Admin views pending doctors at `/api/admin/doctors/pending/`
4. Admin approves/rejects via `/api/admin/doctors/{id}/approve/` or `/reject/`
5. Upon approval, doctor account becomes **active**

## 🩺 Diabetes Prediction

Submit health parameters to get risk analysis:

```bash
POST /api/user/predict/
{
    "pregnancies": 2,
    "glucose": 120,
    "blood_pressure": 80,
    "skin_thickness": 20,
    "insulin": 85,
    "bmi": 25.5,
    "diabetes_pedigree_function": 0.5,
    "age": 35
}
```

Response:
```json
{
    "success": true,
    "data": {
        "prediction": "Non-Diabetic",
        "probability": 0.25,
        "risk_level": "LOW"
    }
}
```

> **Note**: Currently uses a placeholder rule-based algorithm. Replace with actual ML model integration later.

## 📁 Project Structure

```
dia_predict/
├── diapredict/              # Django project settings
│   ├── __init__.py          # PyMySQL initialization
│   ├── settings.py          # Project settings
│   ├── urls.py              # Main URL configuration
│   ├── wsgi.py
│   └── asgi.py
├── core_app/                # Users & Doctors app
│   ├── models.py            # All data models
│   ├── serializers.py       # DRF serializers
│   ├── views.py             # API views
│   ├── urls.py              # API routes
│   ├── permissions.py       # Custom permissions
│   ├── managers.py          # Custom user manager
│   └── admin.py             # Django admin config
├── admin_app/               # Platform administration
│   ├── serializers.py       # Admin serializers
│   ├── views.py             # Admin API views
│   └── urls.py              # Admin routes
├── manage.py
├── requirements.txt
└── README.md
```

## 🔧 Configuration

### Database (settings.py)

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'diapredict_db',
        'USER': 'root',
        'PASSWORD': '',
        'HOST': 'localhost',
        'PORT': '3308',  # XAMPP MySQL port
    }
}
```

### JWT Settings

```python
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(days=1),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
}
```

## 🧪 Testing the APIs

1. Start the server: `python manage.py runserver`
2. Open Swagger UI: http://127.0.0.1:8000/swagger/
3. Register a user
4. Login to get tokens
5. Click "Authorize" in Swagger and enter: `Bearer <access_token>`
6. Test the protected endpoints

## 📝 License

This project is for educational purposes.

## 🤝 Contributing

Feel free to submit issues and enhancement requests!
