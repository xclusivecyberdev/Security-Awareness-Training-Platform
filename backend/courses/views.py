"""
Views for course management.
"""
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Q

from .models import Category, Course, Lesson, CourseEnrollment, LessonProgress
from .serializers import (
    CategorySerializer,
    CourseSerializer,
    CourseListSerializer,
    LessonSerializer,
    CourseEnrollmentSerializer,
    LessonProgressSerializer
)


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for course categories."""

    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    lookup_field = 'slug'


class CourseViewSet(viewsets.ModelViewSet):
    """ViewSet for courses."""

    queryset = Course.objects.filter(is_published=True)
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'slug'

    def get_serializer_class(self):
        """Return appropriate serializer class."""
        if self.action == 'list':
            return CourseListSerializer
        return CourseSerializer

    def get_queryset(self):
        """Filter courses based on user organization."""
        user = self.request.user
        queryset = Course.objects.filter(is_published=True)

        # Filter by organization or public courses
        queryset = queryset.filter(
            Q(organization=user.organization) | Q(organization__isnull=True)
        )

        # Filter by category
        category = self.request.query_params.get('category', None)
        if category:
            queryset = queryset.filter(category__slug=category)

        # Filter by difficulty
        difficulty = self.request.query_params.get('difficulty', None)
        if difficulty:
            queryset = queryset.filter(difficulty_level=difficulty)

        # Filter featured
        if self.request.query_params.get('featured', None) == 'true':
            queryset = queryset.filter(is_featured=True)

        return queryset

    @action(detail=True, methods=['post'])
    def enroll(self, request, slug=None):
        """Enroll user in course."""
        course = self.get_object()

        enrollment, created = CourseEnrollment.objects.get_or_create(
            user=request.user,
            course=course,
            defaults={
                'status': 'in_progress',
                'started_at': timezone.now()
            }
        )

        if not created:
            return Response(
                {'message': 'Already enrolled in this course.'},
                status=status.HTTP_200_OK
            )

        serializer = CourseEnrollmentSerializer(enrollment)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['get'])
    def progress(self, request, slug=None):
        """Get user's progress in course."""
        course = self.get_object()

        try:
            enrollment = CourseEnrollment.objects.get(
                user=request.user,
                course=course
            )
        except CourseEnrollment.DoesNotExist:
            return Response(
                {'message': 'Not enrolled in this course.'},
                status=status.HTTP_404_NOT_FOUND
            )

        lesson_progress = LessonProgress.objects.filter(enrollment=enrollment)

        return Response({
            'enrollment': CourseEnrollmentSerializer(enrollment).data,
            'lesson_progress': LessonProgressSerializer(lesson_progress, many=True).data
        })


class LessonViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for lessons."""

    queryset = Lesson.objects.filter(is_published=True)
    serializer_class = LessonSerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Mark lesson as completed."""
        lesson = self.get_object()

        # Get enrollment
        try:
            enrollment = CourseEnrollment.objects.get(
                user=request.user,
                course=lesson.course
            )
        except CourseEnrollment.DoesNotExist:
            return Response(
                {'message': 'Not enrolled in this course.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Update or create progress
        progress, created = LessonProgress.objects.get_or_create(
            enrollment=enrollment,
            lesson=lesson
        )

        if not progress.is_completed:
            progress.is_completed = True
            progress.completed_at = timezone.now()
            progress.save()

            # Update course progress
            self._update_course_progress(enrollment)

            # Award points
            from gamification.utils import award_points
            award_points(request.user, 10, 'lesson_completed')

        return Response({'message': 'Lesson completed successfully.'})

    def _update_course_progress(self, enrollment):
        """Update overall course progress."""
        total_lessons = enrollment.course.lessons.filter(is_published=True).count()
        if total_lessons == 0:
            return

        completed_lessons = LessonProgress.objects.filter(
            enrollment=enrollment,
            is_completed=True
        ).count()

        progress_percentage = (completed_lessons / total_lessons) * 100
        enrollment.progress_percentage = progress_percentage

        # Mark as completed if all lessons are done
        if progress_percentage == 100:
            enrollment.status = 'completed'
            enrollment.completed_at = timezone.now()

            # Award course completion points
            from gamification.utils import award_points
            award_points(
                enrollment.user,
                enrollment.course.completion_points,
                'course_completed'
            )

        enrollment.save()


class EnrollmentViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for user enrollments."""

    serializer_class = CourseEnrollmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Get enrollments for current user."""
        return CourseEnrollment.objects.filter(user=self.request.user)
