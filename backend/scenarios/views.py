"""
Views for scenarios.
"""
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Q

from .models import Scenario, ScenarioStep, ScenarioChoice, ScenarioAttempt, ScenarioResponse
from .serializers import (
    ScenarioSerializer,
    ScenarioListSerializer,
    ScenarioStepSerializer,
    ScenarioAttemptSerializer,
    ScenarioChoiceWithFeedbackSerializer
)


class ScenarioViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for scenarios."""

    queryset = Scenario.objects.filter(is_published=True)
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        """Return appropriate serializer class."""
        if self.action == 'list':
            return ScenarioListSerializer
        return ScenarioSerializer

    def get_queryset(self):
        """Filter scenarios by organization."""
        user = self.request.user
        return Scenario.objects.filter(
            Q(organization=user.organization) | Q(organization__isnull=True),
            is_published=True
        )

    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        """Start a new scenario attempt."""
        scenario = self.get_object()

        # Get first step
        first_step = scenario.steps.first()
        if not first_step:
            return Response(
                {'error': 'Scenario has no steps.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Create attempt
        attempt = ScenarioAttempt.objects.create(
            user=request.user,
            scenario=scenario,
            current_step=first_step
        )

        return Response({
            'attempt_id': attempt.id,
            'current_step': ScenarioStepSerializer(first_step).data
        })

    @action(detail=True, methods=['post'], url_path='attempts/(?P<attempt_id>[^/.]+)/choose')
    def make_choice(self, request, pk=None, attempt_id=None):
        """Make a choice in the scenario."""
        scenario = self.get_object()

        try:
            attempt = ScenarioAttempt.objects.get(
                id=attempt_id,
                user=request.user,
                scenario=scenario
            )
        except ScenarioAttempt.DoesNotExist:
            return Response(
                {'error': 'Attempt not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        if attempt.is_completed:
            return Response(
                {'error': 'Scenario already completed.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        choice_id = request.data.get('choice_id')
        if not choice_id:
            return Response(
                {'error': 'choice_id is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            choice = ScenarioChoice.objects.get(id=choice_id)
        except ScenarioChoice.DoesNotExist:
            return Response(
                {'error': 'Choice not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Record response
        ScenarioResponse.objects.create(
            attempt=attempt,
            step=attempt.current_step,
            choice=choice
        )

        # Update stats
        attempt.total_choices += 1
        if choice.is_correct:
            attempt.correct_choices += 1

        # Move to next step or complete
        if choice.next_step:
            attempt.current_step = choice.next_step
            attempt.save()

            return Response({
                'feedback': choice.feedback,
                'is_correct': choice.is_correct,
                'next_step': ScenarioStepSerializer(choice.next_step).data
            })
        else:
            # Scenario complete
            attempt.is_completed = True
            attempt.completed_at = timezone.now()

            if attempt.total_choices > 0:
                attempt.score = (attempt.correct_choices / attempt.total_choices) * 100
            else:
                attempt.score = 0

            attempt.save()

            # Award points
            from gamification.utils import award_points
            award_points(request.user, scenario.completion_points, 'scenario_completed')

            return Response({
                'feedback': choice.feedback,
                'is_correct': choice.is_correct,
                'completed': True,
                'score': attempt.score,
                'correct_choices': attempt.correct_choices,
                'total_choices': attempt.total_choices
            })


class ScenarioAttemptViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for scenario attempts."""

    serializer_class = ScenarioAttemptSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Get attempts for current user."""
        return ScenarioAttempt.objects.filter(user=self.request.user)
