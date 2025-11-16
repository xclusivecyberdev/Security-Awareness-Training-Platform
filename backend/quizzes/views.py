"""
Views for quiz management.
"""
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Q, Avg

from .models import Quiz, Question, QuizAttempt, QuestionResponse
from .serializers import (
    QuizSerializer,
    QuizListSerializer,
    QuizAttemptSerializer,
    SubmitAnswerSerializer,
    QuestionWithExplanationSerializer
)


class QuizViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for quizzes."""

    queryset = Quiz.objects.filter(is_published=True)
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        """Return appropriate serializer class."""
        if self.action == 'list':
            return QuizListSerializer
        return QuizSerializer

    def get_queryset(self):
        """Filter quizzes based on user organization."""
        user = self.request.user
        return Quiz.objects.filter(
            Q(organization=user.organization) | Q(organization__isnull=True),
            is_published=True
        )

    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        """Start a new quiz attempt."""
        quiz = self.get_object()

        # Check max attempts
        if quiz.max_attempts > 0:
            attempt_count = QuizAttempt.objects.filter(
                user=request.user,
                quiz=quiz
            ).count()

            if attempt_count >= quiz.max_attempts:
                return Response(
                    {'error': 'Maximum attempts reached.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

        # Create new attempt
        attempt = QuizAttempt.objects.create(
            user=request.user,
            quiz=quiz
        )

        return Response({
            'attempt_id': attempt.id,
            'quiz': QuizSerializer(quiz).data
        })

    @action(detail=True, methods=['post'], url_path='attempts/(?P<attempt_id>[^/.]+)/submit')
    def submit_answer(self, request, pk=None, attempt_id=None):
        """Submit answer for a question."""
        quiz = self.get_object()

        try:
            attempt = QuizAttempt.objects.get(
                id=attempt_id,
                user=request.user,
                quiz=quiz
            )
        except QuizAttempt.DoesNotExist:
            return Response(
                {'error': 'Attempt not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        if attempt.is_completed:
            return Response(
                {'error': 'Quiz already completed.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = SubmitAnswerSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        question_id = serializer.validated_data['question_id']

        try:
            question = Question.objects.get(id=question_id, quiz=quiz)
        except Question.DoesNotExist:
            return Response(
                {'error': 'Question not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Create or update response
        response, created = QuestionResponse.objects.get_or_create(
            attempt=attempt,
            question=question,
            defaults={
                'selected_answers': serializer.validated_data.get('selected_answers', []),
                'text_response': serializer.validated_data.get('text_response', '')
            }
        )

        if not created:
            response.selected_answers = serializer.validated_data.get('selected_answers', [])
            response.text_response = serializer.validated_data.get('text_response', '')
            response.save()

        # Check answer
        response.check_answer()

        return Response({'message': 'Answer submitted successfully.'})

    @action(detail=True, methods=['post'], url_path='attempts/(?P<attempt_id>[^/.]+)/complete')
    def complete_attempt(self, request, pk=None, attempt_id=None):
        """Complete a quiz attempt and calculate score."""
        quiz = self.get_object()

        try:
            attempt = QuizAttempt.objects.get(
                id=attempt_id,
                user=request.user,
                quiz=quiz
            )
        except QuizAttempt.DoesNotExist:
            return Response(
                {'error': 'Attempt not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        if attempt.is_completed:
            return Response(
                {'error': 'Quiz already completed.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Calculate score
        total_points = sum(q.points for q in quiz.questions.all())
        earned_points = sum(r.points_earned for r in attempt.responses.all())

        if total_points > 0:
            score = (earned_points / total_points) * 100
        else:
            score = 0

        attempt.score = score
        attempt.passed = score >= quiz.passing_score
        attempt.completed_at = timezone.now()

        # Calculate time spent
        time_delta = attempt.completed_at - attempt.started_at
        attempt.time_spent = int(time_delta.total_seconds())

        attempt.save()

        # Award points if passed
        if attempt.passed:
            from gamification.utils import award_points
            award_points(request.user, quiz.completion_points, 'quiz_passed')

        # Return results
        return Response({
            'score': attempt.score,
            'passed': attempt.passed,
            'time_spent': attempt.time_spent,
            'results': self._get_detailed_results(attempt, quiz)
        })

    def _get_detailed_results(self, attempt, quiz):
        """Get detailed results for quiz attempt."""
        if not quiz.show_correct_answers:
            return None

        results = []
        for question in quiz.questions.all():
            try:
                response = QuestionResponse.objects.get(
                    attempt=attempt,
                    question=question
                )
                results.append({
                    'question': QuestionWithExplanationSerializer(question).data,
                    'user_response': response.selected_answers or response.text_response,
                    'is_correct': response.is_correct,
                    'points_earned': response.points_earned
                })
            except QuestionResponse.DoesNotExist:
                results.append({
                    'question': QuestionWithExplanationSerializer(question).data,
                    'user_response': None,
                    'is_correct': False,
                    'points_earned': 0
                })

        return results


class QuizAttemptViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for quiz attempts."""

    serializer_class = QuizAttemptSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Get attempts for current user."""
        return QuizAttempt.objects.filter(
            user=self.request.user,
            completed_at__isnull=False
        )
