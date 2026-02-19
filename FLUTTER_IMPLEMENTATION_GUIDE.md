# Flutter Frontend Implementation Guide for DiaPredict

## 📁 Project Structure

```
lib/
├── main.dart
├── config/
│   ├── api_config.dart          # API endpoints & base URL
│   ├── app_routes.dart          # Route definitions
│   └── theme_config.dart        # App theme
├── models/
│   ├── user_model.dart
│   ├── doctor_model.dart
│   ├── appointment_model.dart
│   ├── time_slot_model.dart
│   ├── prediction_model.dart
│   └── api_response.dart
├── services/
│   ├── api_service.dart         # HTTP client wrapper
│   ├── auth_service.dart        # Authentication
│   ├── user_service.dart        # User APIs
│   ├── doctor_service.dart      # Doctor APIs
│   ├── admin_service.dart       # Admin APIs
│   └── storage_service.dart     # Local storage
├── providers/
│   ├── auth_provider.dart
│   ├── user_provider.dart
│   ├── doctor_provider.dart
│   └── admin_provider.dart
├── screens/
│   ├── auth/
│   │   ├── login_screen.dart
│   │   ├── user_register_screen.dart
│   │   └── doctor_register_screen.dart
│   ├── user/
│   │   ├── user_dashboard.dart
│   │   ├── profile_screen.dart
│   │   ├── doctors_list_screen.dart
│   │   ├── doctor_detail_screen.dart
│   │   ├── book_appointment_screen.dart
│   │   ├── appointments_screen.dart
│   │   ├── prediction_screen.dart
│   │   └── feedback_screen.dart
│   ├── doctor/
│   │   ├── doctor_dashboard.dart
│   │   ├── doctor_profile_screen.dart
│   │   ├── availability_screen.dart
│   │   ├── time_slots_screen.dart
│   │   └── doctor_appointments_screen.dart
│   └── admin/
│       ├── admin_dashboard.dart
│       ├── users_management_screen.dart
│       ├── doctor_approvals_screen.dart
│       └── appointments_overview_screen.dart
├── widgets/
│   ├── custom_button.dart
│   ├── custom_text_field.dart
│   ├── loading_widget.dart
│   ├── error_widget.dart
│   └── appointment_card.dart
└── utils/
    ├── validators.dart
    ├── constants.dart
    └── helpers.dart
```

## 🔧 Core Configuration

### 1. API Configuration (`config/api_config.dart`)

```dart
class ApiConfig {
  static const String baseUrl = 'http://your-backend-url:8000';
  static const String apiBase = '$baseUrl/api';
  
  // Auth endpoints
  static const String login = '$apiBase/auth/login/';
  static const String userRegister = '$apiBase/auth/register/';
  static const String doctorRegister = '$apiBase/auth/register/doctor/';
  static const String tokenRefresh = '$apiBase/auth/token/refresh/';
  
  // User endpoints
  static const String userProfile = '$apiBase/user/profile/';
  static const String approvedDoctors = '$apiBase/user/doctors/';
  static String doctorSlots(int doctorId) => '$apiBase/user/doctors/$doctorId/slots/';
  static const String userAppointments = '$apiBase/user/appointments/';
  static String appointmentDetail(int id) => '$apiBase/user/appointments/$id/';
  static const String predict = '$apiBase/user/predict/';
  static const String predictXGBoost = '$apiBase/user/predict/xgboost/';
  static const String userFeedback = '$apiBase/user/feedback/';
  
  // Doctor endpoints
  static const String doctorProfile = '$apiBase/doctor/profile/';
  static const String doctorAvailability = '$apiBase/doctor/availability/';
  static const String doctorTimeSlots = '$apiBase/doctor/timeslots/';
  static String deleteTimeSlot(int id) => '$apiBase/doctor/timeslots/$id/';
  static const String doctorAppointments = '$apiBase/doctor/appointments/';
  static String updateAppointment(int id) => '$apiBase/doctor/appointments/$id/';
  
  // Admin endpoints
  static const String adminDashboard = '$apiBase/admin/api/dashboard/';
  static const String adminUsers = '$apiBase/admin/api/users/';
  static const String pendingDoctors = '$apiBase/admin/api/doctors/pending/';
  static const String approvedDoctorsAdmin = '$apiBase/admin/api/doctors/approved/';
  static const String rejectedDoctors = '$apiBase/admin/api/doctors/rejected/';
  static String approveDoctor(int id) => '$apiBase/admin/api/doctors/$id/approve/';
  static String rejectDoctor(int id) => '$apiBase/admin/api/doctors/$id/reject/';
  static const String adminAppointments = '$apiBase/admin/api/appointments/';
}
```

### 2. Models

#### API Response Model (`models/api_response.dart`)
```dart
class ApiResponse<T> {
  final bool success;
  final String? message;
  final T? data;
  final Map<String, dynamic>? errors;

  ApiResponse({
    required this.success,
    this.message,
    this.data,
    this.errors,
  });

  factory ApiResponse.fromJson(
    Map<String, dynamic> json,
    T Function(dynamic)? fromJsonT,
  ) {
    return ApiResponse<T>(
      success: json['success'] ?? false,
      message: json['message'],
      data: json['data'] != null && fromJsonT != null 
          ? fromJsonT(json['data']) 
          : json['data'],
      errors: json['errors'],
    );
  }
}
```

#### User Model (`models/user_model.dart`)
```dart
class User {
  final int id;
  final String email;
  final String firstName;
  final String lastName;
  final String fullName;
  final String? phone;
  final String role;
  final bool isActive;
  final DateTime dateJoined;

  User({
    required this.id,
    required this.email,
    required this.firstName,
    required this.lastName,
    required this.fullName,
    this.phone,
    required this.role,
    required this.isActive,
    required this.dateJoined,
  });

  factory User.fromJson(Map<String, dynamic> json) {
    return User(
      id: json['id'],
      email: json['email'],
      firstName: json['first_name'],
      lastName: json['last_name'],
      fullName: json['full_name'],
      phone: json['phone'],
      role: json['role'],
      isActive: json['is_active'],
      dateJoined: DateTime.parse(json['date_joined']),
    );
  }

  bool get isUser => role == 'USER';
  bool get isDoctor => role == 'DOCTOR';
  bool get isAdmin => role == 'ADMIN';
}

class UserProfile {
  final int id;
  final User user;
  final DateTime? dateOfBirth;
  final String? gender;
  final String? address;
  final String? city;
  final String? state;
  final String? pincode;
  final String? emergencyContact;
  final String? bloodGroup;

  UserProfile({
    required this.id,
    required this.user,
    this.dateOfBirth,
    this.gender,
    this.address,
    this.city,
    this.state,
    this.pincode,
    this.emergencyContact,
    this.bloodGroup,
  });

  factory UserProfile.fromJson(Map<String, dynamic> json) {
    return UserProfile(
      id: json['id'],
      user: User.fromJson(json['user']),
      dateOfBirth: json['date_of_birth'] != null 
          ? DateTime.parse(json['date_of_birth']) 
          : null,
      gender: json['gender'],
      address: json['address'],
      city: json['city'],
      state: json['state'],
      pincode: json['pincode'],
      emergencyContact: json['emergency_contact'],
      bloodGroup: json['blood_group'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'date_of_birth': dateOfBirth?.toIso8601String().split('T')[0],
      'gender': gender,
      'address': address,
      'city': city,
      'state': state,
      'pincode': pincode,
      'emergency_contact': emergencyContact,
      'blood_group': bloodGroup,
    };
  }
}
```

#### Doctor Model (`models/doctor_model.dart`)
```dart
class DoctorProfile {
  final int id;
  final String fullName;
  final String email;
  final String? phone;
  final String qualification;
  final int experienceYears;
  final String hospitalName;
  final String city;
  final double consultationFee;
  final String? bio;
  final String? approvalStatus;

  DoctorProfile({
    required this.id,
    required this.fullName,
    required this.email,
    this.phone,
    required this.qualification,
    required this.experienceYears,
    required this.hospitalName,
    required this.city,
    required this.consultationFee,
    this.bio,
    this.approvalStatus,
  });

  factory DoctorProfile.fromJson(Map<String, dynamic> json) {
    return DoctorProfile(
      id: json['id'],
      fullName: json['full_name'],
      email: json['email'],
      phone: json['phone'],
      qualification: json['qualification'],
      experienceYears: json['experience_years'],
      hospitalName: json['hospital_name'],
      city: json['city'],
      consultationFee: double.parse(json['consultation_fee'].toString()),
      bio: json['bio'],
      approvalStatus: json['approval_status'],
    );
  }
}
```

#### Appointment Model (`models/appointment_model.dart`)
```dart
class Appointment {
  final int id;
  final int patient;
  final String patientName;
  final int doctor;
  final String doctorName;
  final String date;
  final String startTime;
  final String endTime;
  final int timeSlot;
  final String status;
  final String statusDisplay;
  final String? reason;
  final String? notes;
  final String? cancellationReason;
  final DateTime bookedAt;

  Appointment({
    required this.id,
    required this.patient,
    required this.patientName,
    required this.doctor,
    required this.doctorName,
    required this.date,
    required this.startTime,
    required this.endTime,
    required this.timeSlot,
    required this.status,
    required this.statusDisplay,
    this.reason,
    this.notes,
    this.cancellationReason,
    required this.bookedAt,
  });

  factory Appointment.fromJson(Map<String, dynamic> json) {
    return Appointment(
      id: json['id'],
      patient: json['patient'],
      patientName: json['patient_name'],
      doctor: json['doctor'],
      doctorName: json['doctor_name'],
      date: json['date'],
      startTime: json['start_time'],
      endTime: json['end_time'],
      timeSlot: json['time_slot'],
      status: json['status'],
      statusDisplay: json['status_display'],
      reason: json['reason'],
      notes: json['notes'],
      cancellationReason: json['cancellation_reason'],
      bookedAt: DateTime.parse(json['booked_at']),
    );
  }
}

class TimeSlot {
  final int id;
  final int doctor;
  final String doctorName;
  final String date;
  final String startTime;
  final String endTime;
  final String status;
  final String statusDisplay;

  TimeSlot({
    required this.id,
    required this.doctor,
    required this.doctorName,
    required this.date,
    required this.startTime,
    required this.endTime,
    required this.status,
    required this.statusDisplay,
  });

  factory TimeSlot.fromJson(Map<String, dynamic> json) {
    return TimeSlot(
      id: json['id'],
      doctor: json['doctor'],
      doctorName: json['doctor_name'],
      date: json['date'],
      startTime: json['start_time'],
      endTime: json['end_time'],
      status: json['status'],
      statusDisplay: json['status_display'],
    );
  }

  bool get isAvailable => status == 'AVAILABLE';
}
```

## 🔐 Services Layer

### API Service (`services/api_service.dart`)
```dart
import 'package:http/http.dart' as http;
import 'dart:convert';
import '../config/api_config.dart';
import 'storage_service.dart';

class ApiService {
  final StorageService _storage = StorageService();

  Future<Map<String, String>> _getHeaders({bool needsAuth = true}) async {
    final headers = {
      'Content-Type': 'application/json',
    };

    if (needsAuth) {
      final token = await _storage.getAccessToken();
      if (token != null) {
        headers['Authorization'] = 'Bearer $token';
      }
    }

    return headers;
  }

  Future<http.Response> get(String url, {bool needsAuth = true}) async {
    final headers = await _getHeaders(needsAuth: needsAuth);
    final response = await http.get(Uri.parse(url), headers: headers);
    return _handleResponse(response);
  }

  Future<http.Response> post(
    String url,
    Map<String, dynamic> body, {
    bool needsAuth = true,
  }) async {
    final headers = await _getHeaders(needsAuth: needsAuth);
    final response = await http.post(
      Uri.parse(url),
      headers: headers,
      body: jsonEncode(body),
    );
    return _handleResponse(response);
  }

  Future<http.Response> put(
    String url,
    Map<String, dynamic> body, {
    bool needsAuth = true,
  }) async {
    final headers = await _getHeaders(needsAuth: needsAuth);
    final response = await http.put(
      Uri.parse(url),
      headers: headers,
      body: jsonEncode(body),
    );
    return _handleResponse(response);
  }

  Future<http.Response> patch(
    String url,
    Map<String, dynamic> body, {
    bool needsAuth = true,
  }) async {
    final headers = await _getHeaders(needsAuth: needsAuth);
    final response = await http.patch(
      Uri.parse(url),
      headers: headers,
      body: jsonEncode(body),
    );
    return _handleResponse(response);
  }

  Future<http.Response> delete(String url, {bool needsAuth = true}) async {
    final headers = await _getHeaders(needsAuth: needsAuth);
    final response = await http.delete(Uri.parse(url), headers: headers);
    return _handleResponse(response);
  }

  http.Response _handleResponse(http.Response response) {
    if (response.statusCode == 401) {
      // Token expired, handle refresh or logout
      throw Exception('Unauthorized');
    }
    return response;
  }
}
```

### Auth Service (`services/auth_service.dart`)
```dart
import 'dart:convert';
import 'api_service.dart';
import 'storage_service.dart';
import '../config/api_config.dart';
import '../models/user_model.dart';
import '../models/api_response.dart';

class AuthService {
  final ApiService _api = ApiService();
  final StorageService _storage = StorageService();

  Future<ApiResponse<Map<String, dynamic>>> login(
    String email,
    String password,
  ) async {
    try {
      final response = await _api.post(
        ApiConfig.login,
        {'email': email, 'password': password},
        needsAuth: false,
      );

      final jsonResponse = jsonDecode(response.body);
      
      if (response.statusCode == 200 && jsonResponse['success']) {
        // Save tokens
        await _storage.saveTokens(
          jsonResponse['data']['tokens']['access'],
          jsonResponse['data']['tokens']['refresh'],
        );
        
        // Save user data
        await _storage.saveUser(jsonResponse['data']['user']);
        
        return ApiResponse<Map<String, dynamic>>(
          success: true,
          message: jsonResponse['message'],
          data: jsonResponse['data'],
        );
      }

      return ApiResponse<Map<String, dynamic>>(
        success: false,
        message: jsonResponse['message'],
        errors: jsonResponse['errors'],
      );
    } catch (e) {
      return ApiResponse<Map<String, dynamic>>(
        success: false,
        message: 'Login failed: $e',
      );
    }
  }

  Future<ApiResponse<Map<String, dynamic>>> registerUser(
    Map<String, dynamic> userData,
  ) async {
    try {
      final response = await _api.post(
        ApiConfig.userRegister,
        userData,
        needsAuth: false,
      );

      final jsonResponse = jsonDecode(response.body);
      
      if (response.statusCode == 201 && jsonResponse['success']) {
        // Auto-login after registration
        await _storage.saveTokens(
          jsonResponse['data']['tokens']['access'],
          jsonResponse['data']['tokens']['refresh'],
        );
        await _storage.saveUser(jsonResponse['data']['user']);
      }

      return ApiResponse<Map<String, dynamic>>.fromJson(
        jsonResponse,
        (data) => data as Map<String, dynamic>,
      );
    } catch (e) {
      return ApiResponse<Map<String, dynamic>>(
        success: false,
        message: 'Registration failed: $e',
      );
    }
  }

  Future<ApiResponse<Map<String, dynamic>>> registerDoctor(
    Map<String, dynamic> doctorData,
  ) async {
    try {
      final response = await _api.post(
        ApiConfig.doctorRegister,
        doctorData,
        needsAuth: false,
      );

      final jsonResponse = jsonDecode(response.body);
      
      return ApiResponse<Map<String, dynamic>>.fromJson(
        jsonResponse,
        (data) => data as Map<String, dynamic>,
      );
    } catch (e) {
      return ApiResponse<Map<String, dynamic>>(
        success: false,
        message: 'Doctor registration failed: $e',
      );
    }
  }

  Future<void> logout() async {
    await _storage.clearAll();
  }

  Future<User?> getCurrentUser() async {
    return await _storage.getUser();
  }

  Future<bool> isLoggedIn() async {
    final token = await _storage.getAccessToken();
    return token != null;
  }
}
```

### Storage Service (`services/storage_service.dart`)
```dart
import 'package:shared_preferences/shared_preferences.dart';
import 'dart:convert';
import '../models/user_model.dart';

class StorageService {
  static const String _accessTokenKey = 'access_token';
  static const String _refreshTokenKey = 'refresh_token';
  static const String _userKey = 'user_data';

  Future<void> saveTokens(String accessToken, String refreshToken) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(_accessTokenKey, accessToken);
    await prefs.setString(_refreshTokenKey, refreshToken);
  }

  Future<String?> getAccessToken() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getString(_accessTokenKey);
  }

  Future<String?> getRefreshToken() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getString(_refreshTokenKey);
  }

  Future<void> saveUser(Map<String, dynamic> userData) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(_userKey, jsonEncode(userData));
  }

  Future<User?> getUser() async {
    final prefs = await SharedPreferences.getInstance();
    final userJson = prefs.getString(_userKey);
    if (userJson != null) {
      return User.fromJson(jsonDecode(userJson));
    }
    return null;
  }

  Future<void> clearAll() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.clear();
  }
}
```

## 🎨 Provider Pattern

### Auth Provider (`providers/auth_provider.dart`)
```dart
import 'package:flutter/material.dart';
import '../models/user_model.dart';
import '../services/auth_service.dart';

class AuthProvider with ChangeNotifier {
  final AuthService _authService = AuthService();
  User? _currentUser;
  bool _isLoading = false;
  String? _errorMessage;

  User? get currentUser => _currentUser;
  bool get isLoading => _isLoading;
  String? get errorMessage => _errorMessage;
  bool get isLoggedIn => _currentUser != null;

  Future<void> checkAuthStatus() async {
    _currentUser = await _authService.getCurrentUser();
    notifyListeners();
  }

  Future<bool> login(String email, String password) async {
    _isLoading = true;
    _errorMessage = null;
    notifyListeners();

    final response = await _authService.login(email, password);
    
    _isLoading = false;
    
    if (response.success) {
      _currentUser = User.fromJson(response.data!['user']);
      notifyListeners();
      return true;
    } else {
      _errorMessage = response.message ?? 'Login failed';
      notifyListeners();
      return false;
    }
  }

  Future<bool> registerUser(Map<String, dynamic> userData) async {
    _isLoading = true;
    _errorMessage = null;
    notifyListeners();

    final response = await _authService.registerUser(userData);
    
    _isLoading = false;
    
    if (response.success) {
      _currentUser = User.fromJson(response.data!['user']);
      notifyListeners();
      return true;
    } else {
      _errorMessage = response.message ?? 'Registration failed';
      notifyListeners();
      return false;
    }
  }

  Future<void> logout() async {
    await _authService.logout();
    _currentUser = null;
    notifyListeners();
  }
}
```

## 📱 Key Screens Implementation

### Login Screen (`screens/auth/login_screen.dart`)
```dart
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../providers/auth_provider.dart';

class LoginScreen extends StatefulWidget {
  @override
  _LoginScreenState createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final _formKey = GlobalKey<FormState>();
  final _emailController = TextEditingController();
  final _passwordController = TextEditingController();

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: Padding(
          padding: EdgeInsets.all(24.0),
          child: Form(
            key: _formKey,
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Text('DiaPredict', style: TextStyle(fontSize: 32, fontWeight: FontWeight.bold)),
                SizedBox(height: 48),
                TextFormField(
                  controller: _emailController,
                  decoration: InputDecoration(labelText: 'Email'),
                  keyboardType: TextInputType.emailAddress,
                  validator: (value) {
                    if (value == null || value.isEmpty) {
                      return 'Please enter email';
                    }
                    return null;
                  },
                ),
                SizedBox(height: 16),
                TextFormField(
                  controller: _passwordController,
                  decoration: InputDecoration(labelText: 'Password'),
                  obscureText: true,
                  validator: (value) {
                    if (value == null || value.isEmpty) {
                      return 'Please enter password';
                    }
                    return null;
                  },
                ),
                SizedBox(height: 24),
                Consumer<AuthProvider>(
                  builder: (context, authProvider, child) {
                    if (authProvider.isLoading) {
                      return CircularProgressIndicator();
                    }
                    
                    return ElevatedButton(
                      onPressed: () async {
                        if (_formKey.currentState!.validate()) {
                          final success = await authProvider.login(
                            _emailController.text,
                            _passwordController.text,
                          );
                          
                          if (success) {
                            final user = authProvider.currentUser!;
                            if (user.isUser) {
                              Navigator.pushReplacementNamed(context, '/user-dashboard');
                            } else if (user.isDoctor) {
                              Navigator.pushReplacementNamed(context, '/doctor-dashboard');
                            } else if (user.isAdmin) {
                              Navigator.pushReplacementNamed(context, '/admin-dashboard');
                            }
                          } else {
                            ScaffoldMessenger.of(context).showSnackBar(
                              SnackBar(content: Text(authProvider.errorMessage ?? 'Login failed')),
                            );
                          }
                        }
                      },
                      child: Text('Login'),
                    );
                  },
                ),
                SizedBox(height: 16),
                Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    TextButton(
                      onPressed: () => Navigator.pushNamed(context, '/user-register'),
                      child: Text('Register as User'),
                    ),
                    TextButton(
                      onPressed: () => Navigator.pushNamed(context, '/doctor-register'),
                      child: Text('Register as Doctor'),
                    ),
                  ],
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
```

## 🚀 Main App Setup

### main.dart
```dart
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'providers/auth_provider.dart';
import 'screens/auth/login_screen.dart';
import 'config/app_routes.dart';

void main() {
  runApp(MyApp());
}

class MyApp extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return MultiProvider(
      providers: [
        ChangeNotifierProvider(create: (_) => AuthProvider()),
        // Add other providers here
      ],
      child: MaterialApp(
        title: 'DiaPredict',
        theme: ThemeData(
          primarySwatch: Colors.blue,
          visualDensity: VisualDensity.adaptivePlatformDensity,
        ),
        home: LoginScreen(),
        routes: AppRoutes.routes,
      ),
    );
  }
}
```

## 📦 Required Dependencies (pubspec.yaml)

```yaml
dependencies:
  flutter:
    sdk: flutter
  
  # State Management
  provider: ^6.0.5
  
  # HTTP & API
  http: ^1.1.0
  
  # Local Storage
  shared_preferences: ^2.2.2
  
  # Date & Time
  intl: ^0.18.1
  
  # UI Components
  flutter_spinkit: ^5.2.0
  
  # Forms
  flutter_form_builder: ^9.1.1
```

## 🎯 Implementation Checklist

- [ ] Set up project structure
- [ ] Configure API endpoints in `api_config.dart`
- [ ] Implement all models with fromJson/toJson
- [ ] Create API service with auth headers
- [ ] Implement storage service for tokens
- [ ] Create auth service (login, register, logout)
- [ ] Set up providers for state management
- [ ] Build login screen with role-based routing
- [ ] Implement user registration
- [ ] Implement doctor registration
- [ ] Create user dashboard
- [ ] Build doctor listing & booking flow
- [ ] Implement appointment management
- [ ] Create prediction screens
- [ ] Build doctor dashboard
- [ ] Implement admin panel
- [ ] Add error handling & loading states
- [ ] Test all user flows

## 💡 Best Practices

1. **Error Handling**: Always wrap API calls in try-catch
2. **Loading States**: Show loading indicators during API calls
3. **Token Management**: Auto-refresh tokens before expiry
4. **Validation**: Validate all forms before submission
5. **User Feedback**: Show success/error messages
6. **Offline Support**: Handle network errors gracefully
7. **Security**: Never log sensitive data
8. **Code Organization**: Keep business logic in services/providers
9. **Reusable Widgets**: Create custom widgets for common UI elements
10. **Testing**: Write unit tests for services and providers
