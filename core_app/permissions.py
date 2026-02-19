"""
Core App Permissions for DiaPredict Platform

Custom permission classes for role-based access control.
"""
from rest_framework import permissions


class IsAdminUser(permissions.BasePermission):
    """
    Permission class for admin-only access.
    Only users with ADMIN role can access.
    """
    
    message = "Admin access required."
    
    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.role == 'ADMIN'
        )


class IsDoctorUser(permissions.BasePermission):
    """
    Permission class for doctor-only access.
    Only users with DOCTOR role can access.
    """
    
    message = "Doctor access required."
    
    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.role == 'DOCTOR'
        )


class IsRegularUser(permissions.BasePermission):
    """
    Permission class for regular user access.
    Only users with USER role can access.
    """
    
    message = "User access required."
    
    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.role == 'USER'
        )


class IsDoctorApproved(permissions.BasePermission):
    """
    Permission class for approved doctors only.
    Doctor must be approved by admin to access.
    """
    
    message = "Your doctor account is pending approval."
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        if request.user.role != 'DOCTOR':
            return False
        
        # Check if doctor has approved profile
        try:
            return (
                hasattr(request.user, 'doctor_profile') and
                request.user.doctor_profile.approval_status == 'APPROVED'
            )
        except Exception:
            return False


class IsOwnerOrAdmin(permissions.BasePermission):
    """
    Permission class for object owners or admins.
    User must own the object or be an admin.
    """
    
    message = "You don't have permission to access this resource."
    
    def has_object_permission(self, request, view, obj):
        # Admin has full access
        if request.user.role == 'ADMIN':
            return True
        
        # Check if user owns the object
        if hasattr(obj, 'user'):
            return obj.user == request.user
        
        return obj == request.user


class IsDoctorOrAdmin(permissions.BasePermission):
    """
    Permission class for doctors or admins.
    """
    
    message = "Doctor or Admin access required."
    
    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.role in ['DOCTOR', 'ADMIN']
        )


class IsUserOrDoctor(permissions.BasePermission):
    """
    Permission class for regular users or doctors.
    Excludes admin users.
    """
    
    message = "User or Doctor access required."
    
    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.role in ['USER', 'DOCTOR']
        )
