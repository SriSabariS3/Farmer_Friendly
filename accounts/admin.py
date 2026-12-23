from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, OTPVerification


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name',
                    'role', 'is_verified', 'is_active']
    list_filter = ['role', 'is_verified', 'is_active', 'is_staff']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    fieldsets = UserAdmin.fieldsets + (
        ('Role & Verification',
         {'fields': ('role', 'phone', 'address', 'is_verified', 'profile_picture')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Role & Verification',
         {'fields': ('role', 'email', 'first_name', 'last_name', 'is_verified')}),
    )


@admin.register(OTPVerification)
class OTPAdmin(admin.ModelAdmin):
    list_display = ['user', 'otp_code', 'created_at', 'is_used']
    search_fields = ['user__username', 'user__email']