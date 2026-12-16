from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import CareAssignment, Doctor, Patient

User = get_user_model()


class ClinicalAPITests(APITestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(
            email="nurse.a@clinic.org",
            name="Nurse A",
            password="StrongPassword!2026",
        )
        self.user_b = User.objects.create_user(
            email="nurse.b@clinic.org",
            name="Nurse B",
            password="StrongPassword!2026",
        )

    def _authenticate(self, user):
        self.client.force_authenticate(user=user)

    def test_unauthenticated_requests_rejected(self):
        for url_name in ("patient-list", "doctor-list", "mapping-list-create"):
            res = self.client.get(reverse(url_name))
            self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_patient_crud_and_ownership_isolation(self):
        self._authenticate(self.user_a)
        create_res = self.client.post(
            reverse("patient-list"),
            {
                "name": "Arjun Mehta",
                "age": 42,
                "gender": "male",
                "blood_group": "O+",
                "phone": "+91 9876543210",
                "address": "14 MG Road, Bengaluru",
                "medical_notes": "Mild penicillin allergy",
            },
            format="json",
        )
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
        patient_id = create_res.data["id"]

        list_res = self.client.get(reverse("patient-list"))
        self.assertEqual(list_res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(list_res.data), 1)

        update_res = self.client.put(
            reverse("patient-detail", args=[patient_id]),
            {
                "name": "Arjun Mehta",
                "age": 43,
                "gender": "male",
                "blood_group": "O+",
                "phone": "+91 9876543210",
                "address": "14 MG Road, Bengaluru",
                "medical_notes": "Updated intake note",
            },
            format="json",
        )
        self.assertEqual(update_res.status_code, status.HTTP_200_OK)
        self.assertEqual(update_res.data["age"], 43)

        # User B should not see or access User A's patient
        self._authenticate(self.user_b)
        self.assertEqual(len(self.client.get(reverse("patient-list")).data), 0)
        other_get = self.client.get(reverse("patient-detail", args=[patient_id]))
        self.assertEqual(other_get.status_code, status.HTTP_404_NOT_FOUND)

        self._authenticate(self.user_a)
        del_res = self.client.delete(reverse("patient-detail", args=[patient_id]))
        self.assertEqual(del_res.status_code, status.HTTP_204_NO_CONTENT)

    def test_doctor_crud_and_filtering(self):
        self._authenticate(self.user_a)
        doc_res = self.client.post(
            reverse("doctor-list"),
            {
                "name": "Kavita Rao",
                "specialization": "Cardiology",
                "license_number": "MED-KA-9042",
                "email": "kavita.rao@clinic.org",
                "phone": "+91 9123456789",
                "department": "Cardiac Care",
                "years_of_experience": 12,
            },
            format="json",
        )
        self.assertEqual(doc_res.status_code, status.HTTP_201_CREATED)
        doc_id = doc_res.data["id"]

        filter_res = self.client.get(reverse("doctor-list"), {"specialization": "cardio"})
        self.assertEqual(filter_res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(filter_res.data), 1)

        get_res = self.client.get(reverse("doctor-detail", args=[doc_id]))
        self.assertEqual(get_res.status_code, status.HTTP_200_OK)
        self.assertEqual(get_res.data["license_number"], "MED-KA-9042")

        del_res = self.client.delete(reverse("doctor-detail", args=[doc_id]))
        self.assertEqual(del_res.status_code, status.HTTP_204_NO_CONTENT)

    def test_patient_doctor_mapping_lifecycle(self):
        patient = Patient.objects.create(
            created_by=self.user_a,
            name="Neha Kapoor",
            age=29,
            gender="female",
            phone="9988776655",
        )
        doctor = Doctor.objects.create(
            created_by=self.user_a,
            name="Rohan Sen",
            specialization="Neurology",
            license_number="MED-DL-3311",
            email="rohan.sen@clinic.org",
            phone="9811223344",
        )
        unavailable_doc = Doctor.objects.create(
            created_by=self.user_a,
            name="S. Verma",
            specialization="Orthopedics",
            license_number="MED-MH-1102",
            email="s.verma@clinic.org",
            phone="9811223300",
            is_accepting_patients=False,
        )

        self._authenticate(self.user_a)

        # Assign doctor to patient
        map_res = self.client.post(
            reverse("mapping-list-create"),
            {
                "patient": patient.id,
                "doctor": doctor.id,
                "care_role": "specialist",
                "handoff_notes": "Referred for migraine evaluation.",
            },
            format="json",
        )
        self.assertEqual(map_res.status_code, status.HTTP_201_CREATED)
        mapping_id = map_res.data["id"]

        # Duplicate mapping rejected
        dup_res = self.client.post(
            reverse("mapping-list-create"),
            {"patient": patient.id, "doctor": doctor.id},
            format="json",
        )
        self.assertEqual(dup_res.status_code, status.HTTP_400_BAD_REQUEST)

        # Unavailable doctor rejected
        unavail_res = self.client.post(
            reverse("mapping-list-create"),
            {"patient": patient.id, "doctor": unavailable_doc.id},
            format="json",
        )
        self.assertEqual(unavail_res.status_code, status.HTTP_400_BAD_REQUEST)

        # List all mappings
        list_res = self.client.get(reverse("mapping-list-create"))
        self.assertEqual(list_res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(list_res.data), 1)

        # Get doctors assigned to specific patient
        patient_docs_res = self.client.get(reverse("mapping-detail", args=[patient.id]))
        self.assertEqual(patient_docs_res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(patient_docs_res.data["assigned_doctors"]), 1)
        self.assertEqual(
            patient_docs_res.data["assigned_doctors"][0]["doctor"]["name"],
            "Rohan Sen",
        )

        # Remove mapping
        del_res = self.client.delete(reverse("mapping-detail", args=[mapping_id]))
        self.assertEqual(del_res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(CareAssignment.objects.filter(id=mapping_id).exists())
