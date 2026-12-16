import re

from rest_framework import serializers

from .models import CareAssignment, Doctor, Patient

PHONE_RE = re.compile(r"^\+?[0-9\-\s()]{7,20}$")


def validate_phone_format(value):
    cleaned = value.strip()
    if not PHONE_RE.match(cleaned):
        raise serializers.ValidationError(
            "Enter a valid phone number (7-20 digits, optional +, spaces, or dashes)."
        )
    return cleaned


class PatientSerializer(serializers.ModelSerializer):
    created_by = serializers.ReadOnlyField(source="created_by.email")

    class Meta:
        model = Patient
        fields = (
            "id",
            "name",
            "age",
            "gender",
            "blood_group",
            "phone",
            "address",
            "medical_notes",
            "created_by",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_by", "created_at", "updated_at")

    def validate_name(self, value):
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise serializers.ValidationError("Patient name must be at least 2 characters.")
        return cleaned

    def validate_phone(self, value):
        return validate_phone_format(value)


class DoctorSerializer(serializers.ModelSerializer):
    created_by = serializers.ReadOnlyField(source="created_by.email")

    class Meta:
        model = Doctor
        fields = (
            "id",
            "name",
            "specialization",
            "license_number",
            "email",
            "phone",
            "department",
            "years_of_experience",
            "is_accepting_patients",
            "created_by",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_by", "created_at", "updated_at")

    def validate_name(self, value):
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise serializers.ValidationError("Doctor name must be at least 2 characters.")
        return cleaned

    def validate_email(self, value):
        return value.strip().lower()

    def validate_license_number(self, value):
        cleaned = value.strip().upper()
        if len(cleaned) < 4:
            raise serializers.ValidationError("License number must be at least 4 characters.")
        return cleaned

    def validate_phone(self, value):
        return validate_phone_format(value)


class PatientBriefSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = ("id", "name", "age", "gender", "phone")


class DoctorBriefSerializer(serializers.ModelSerializer):
    class Meta:
        model = Doctor
        fields = ("id", "name", "specialization", "department", "license_number", "email", "phone")


class CareAssignmentSerializer(serializers.ModelSerializer):
    patient_details = PatientBriefSerializer(source="patient", read_only=True)
    doctor_details = DoctorBriefSerializer(source="doctor", read_only=True)
    assigned_by = serializers.ReadOnlyField(source="assigned_by.email")

    class Meta:
        model = CareAssignment
        fields = (
            "id",
            "patient",
            "doctor",
            "care_role",
            "handoff_notes",
            "assigned_by",
            "assigned_at",
            "patient_details",
            "doctor_details",
        )
        read_only_fields = ("id", "assigned_by", "assigned_at", "patient_details", "doctor_details")

    def validate(self, attrs):
        request = self.context.get("request")
        patient = attrs.get("patient")
        doctor = attrs.get("doctor")

        if request and patient.created_by_id != request.user.id:
            raise serializers.ValidationError(
                {"patient": "You can only assign doctors to patients you created."}
            )

        if not doctor.is_accepting_patients:
            raise serializers.ValidationError(
                {"doctor": "This doctor is currently not accepting new patients."}
            )

        if CareAssignment.objects.filter(patient=patient, doctor=doctor).exists():
            raise serializers.ValidationError(
                "This doctor is already assigned to the selected patient."
            )

        return attrs


class PatientDoctorAssignmentSerializer(serializers.ModelSerializer):
    mapping_id = serializers.IntegerField(source="id", read_only=True)
    doctor = DoctorBriefSerializer(read_only=True)

    class Meta:
        model = CareAssignment
        fields = ("mapping_id", "care_role", "handoff_notes", "assigned_at", "doctor")
