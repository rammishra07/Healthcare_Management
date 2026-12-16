from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import CareAssignment, Doctor, Patient
from .permissions import IsPatientOwner
from .serializers import (
    CareAssignmentSerializer,
    DoctorSerializer,
    PatientBriefSerializer,
    PatientDoctorAssignmentSerializer,
    PatientSerializer,
)


class PatientViewSet(viewsets.ModelViewSet):
    serializer_class = PatientSerializer
    permission_classes = (IsAuthenticated, IsPatientOwner)

    def get_queryset(self):
        queryset = Patient.objects.filter(created_by=self.request.user)
        search = self.request.query_params.get("search")
        if search:
            queryset = queryset.filter(name__icontains=search.strip())
        return queryset

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class DoctorViewSet(viewsets.ModelViewSet):
    serializer_class = DoctorSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        queryset = Doctor.objects.all()
        specialization = self.request.query_params.get("specialization")
        accepting = self.request.query_params.get("accepting")
        if specialization:
            queryset = queryset.filter(specialization__icontains=specialization.strip())
        if accepting is not None and accepting.lower() in ("true", "false"):
            queryset = queryset.filter(is_accepting_patients=(accepting.lower() == "true"))
        return queryset

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class MappingListCreateView(APIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        mappings = (
            CareAssignment.objects.filter(patient__created_by=request.user)
            .select_related("patient", "doctor", "assigned_by")
        )
        serializer = CareAssignmentSerializer(mappings, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = CareAssignmentSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        assignment = serializer.save(assigned_by=request.user)
        return Response(
            CareAssignmentSerializer(assignment).data,
            status=status.HTTP_201_CREATED,
        )


class MappingDetailView(APIView):
    """
    GET /api/mappings/<patient_id>/ returns all doctors assigned to that patient.
    DELETE /api/mappings/<id>/ removes a specific patient-doctor mapping by mapping ID.
    """

    permission_classes = (IsAuthenticated,)

    def get(self, request, pk):
        patient = get_object_or_404(Patient, pk=pk, created_by=request.user)
        assignments = (
            CareAssignment.objects.filter(patient=patient)
            .select_related("doctor")
        )
        return Response(
            {
                "patient": PatientBriefSerializer(patient).data,
                "assigned_doctors": PatientDoctorAssignmentSerializer(assignments, many=True).data,
            },
            status=status.HTTP_200_OK,
        )

    def delete(self, request, pk):
        assignment = get_object_or_404(
            CareAssignment,
            pk=pk,
            patient__created_by=request.user,
        )
        assignment.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
