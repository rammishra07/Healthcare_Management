from django.contrib import admin

from .models import CareAssignment, Doctor, Patient


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "age", "gender", "phone", "created_by", "created_at")
    list_filter = ("gender", "blood_group")
    search_fields = ("name", "phone")


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "specialization", "license_number", "is_accepting_patients")
    list_filter = ("specialization", "is_accepting_patients")
    search_fields = ("name", "license_number", "email")


@admin.register(CareAssignment)
class CareAssignmentAdmin(admin.ModelAdmin):
    list_display = ("id", "patient", "doctor", "care_role", "assigned_by", "assigned_at")
    list_filter = ("care_role",)
