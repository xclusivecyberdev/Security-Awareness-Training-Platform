"""
Views for organization management.
"""
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.contrib.auth import get_user_model

from .models import Organization, OrganizationSettings
from .serializers import (
    OrganizationSerializer,
    OrganizationCreateSerializer,
    OrganizationSettingsSerializer
)
from .permissions import IsOrganizationAdmin

User = get_user_model()


class OrganizationViewSet(viewsets.ModelViewSet):
    """ViewSet for organization management."""

    queryset = Organization.objects.all()
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        """Return appropriate serializer class."""
        if self.action == 'create':
            return OrganizationCreateSerializer
        return OrganizationSerializer

    def get_permissions(self):
        """Set permissions based on action."""
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            permission_classes = [permissions.IsAuthenticated, IsOrganizationAdmin]
        else:
            permission_classes = [permissions.IsAuthenticated]
        return [permission() for permission in permission_classes]

    def get_queryset(self):
        """Filter queryset based on user role."""
        user = self.request.user

        if user.is_superuser:
            return Organization.objects.all()

        if user.organization:
            return Organization.objects.filter(id=user.organization.id)

        return Organization.objects.none()

    @action(detail=True, methods=['get', 'patch'], permission_classes=[IsOrganizationAdmin])
    def settings(self, request, pk=None):
        """Get or update organization settings."""
        organization = self.get_object()

        settings, created = OrganizationSettings.objects.get_or_create(
            organization=organization
        )

        if request.method == 'PATCH':
            serializer = OrganizationSettingsSerializer(
                settings,
                data=request.data,
                partial=True
            )
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        serializer = OrganizationSettingsSerializer(settings)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def users(self, request, pk=None):
        """Get users in organization."""
        organization = self.get_object()
        users = organization.users.all()

        from accounts.serializers import UserSerializer
        serializer = UserSerializer(users, many=True)

        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def statistics(self, request, pk=None):
        """Get organization statistics."""
        organization = self.get_object()

        from courses.models import CourseEnrollment
        from quizzes.models import QuizAttempt
        from certificates.models import Certificate

        total_users = organization.users.count()
        active_users = organization.users.filter(is_active=True).count()
        total_enrollments = CourseEnrollment.objects.filter(
            user__organization=organization
        ).count()
        completed_enrollments = CourseEnrollment.objects.filter(
            user__organization=organization,
            status='completed'
        ).count()
        total_quiz_attempts = QuizAttempt.objects.filter(
            user__organization=organization
        ).count()
        total_certificates = Certificate.objects.filter(
            user__organization=organization
        ).count()

        return Response({
            'total_users': total_users,
            'active_users': active_users,
            'total_enrollments': total_enrollments,
            'completed_enrollments': completed_enrollments,
            'completion_rate': (completed_enrollments / total_enrollments * 100) if total_enrollments > 0 else 0,
            'total_quiz_attempts': total_quiz_attempts,
            'total_certificates': total_certificates,
        })
