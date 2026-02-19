"""
Custom User Manager for DiaPredict Platform

Handles user creation with role-based access control.
"""
from django.contrib.auth.models import BaseUserManager


class CustomUserManager(BaseUserManager):
    """
    Custom user manager for CustomUser model.
    Supports creation of regular users, doctors, admins, and superusers.
    """
    
    def create_user(self, email, password=None, **extra_fields):
        """
        Create and save a regular user with the given email and password.
        
        Args:
            email: User's email address (required)
            password: User's password
            **extra_fields: Additional fields for the user model
            
        Returns:
            CustomUser instance
            
        Raises:
            ValueError: If email is not provided
        """
        if not email:
            raise ValueError('The Email field must be set')
        
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, password=None, **extra_fields):
        """
        Create and save a superuser with the given email and password.
        
        Args:
            email: Superuser's email address
            password: Superuser's password
            **extra_fields: Additional fields
            
        Returns:
            CustomUser instance with admin privileges
        """
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('role', 'ADMIN')
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        
        return self.create_user(email, password, **extra_fields)
    
    def create_doctor(self, email, password=None, **extra_fields):
        """
        Create a doctor user (inactive until admin approval).
        
        Args:
            email: Doctor's email address
            password: Doctor's password
            **extra_fields: Additional fields
            
        Returns:
            CustomUser instance with DOCTOR role
        """
        extra_fields.setdefault('role', 'DOCTOR')
        extra_fields.setdefault('is_active', False)  # Inactive until approved
        
        return self.create_user(email, password, **extra_fields)
    
    def create_regular_user(self, email, password=None, **extra_fields):
        """
        Create a regular platform user.
        
        Args:
            email: User's email address
            password: User's password
            **extra_fields: Additional fields
            
        Returns:
            CustomUser instance with USER role
        """
        extra_fields.setdefault('role', 'USER')
        extra_fields.setdefault('is_active', True)
        
        return self.create_user(email, password, **extra_fields)
