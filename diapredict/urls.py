"""
URL configuration for diapredict project.

DiaPredict - Intelligent Diabetes Risk Analysis Platform
"""
from django.contrib import admin
from django.urls import path, include, re_path
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

# Swagger/OpenAPI Schema Configuration
schema_view = get_schema_view(
    openapi.Info(
        title="DiaPredict API",
        default_version='v1',
        description="""
        DiaPredict - Intelligent Diabetes Risk Analysis Platform
        
        ## Overview
        This API provides endpoints for:
        - **User Management**: Registration, authentication, and profile management
        - **Doctor Management**: Doctor registration, availability, and appointment management
        - **Admin Operations**: User management, doctor approvals, and system oversight
        - **Health Analysis**: Submit health parameters and get diabetes risk predictions
        
        ## Authentication
        All protected endpoints require JWT Bearer token authentication.
        Use the `/api/auth/login/` endpoint to obtain access and refresh tokens.
        
        ## Roles
        - **USER**: Regular platform users who can book appointments and get predictions
        - **DOCTOR**: Healthcare professionals who can manage availability and appointments
        - **ADMIN**: Platform administrators with full system access
        """,
        terms_of_service="https://www.diapredict.com/terms/",
        contact=openapi.Contact(email="support@diapredict.com"),
        license=openapi.License(name="MIT License"),
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
)

urlpatterns = [
    # Swagger Documentation
    re_path(r'^swagger(?P<format>\.json|\.yaml)$', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),

    # Django Admin
    path('admin/', admin.site.urls),
    
    # API Endpoints
    path('api/', include('core_app.urls')),
    path('api/admin/', include('admin_app.urls')),
    
    # Admin Dashboard (Template-based)
    path('admin-app/', include('admin_app.urls')),
]

from django.conf import settings
from django.conf.urls.static import static

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
