"""
Serializers for courses.
"""
from rest_framework import serializers
from .models import Category, Course, Lesson, CourseEnrollment, LessonProgress


class CategorySerializer(serializers.ModelSerializer):
    """Serializer for category model."""

    course_count = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'icon', 'order', 'course_count']

    def get_course_count(self, obj):
        return obj.courses.filter(is_published=True).count()


class LessonSerializer(serializers.ModelSerializer):
    """Serializer for lesson model."""

    class Meta:
        model = Lesson
        fields = [
            'id', 'title', 'order', 'content_type', 'content',
            'video_url', 'video_duration', 'attachment',
            'quiz', 'is_published'
        ]


class CourseSerializer(serializers.ModelSerializer):
    """Serializer for course model."""

    category_name = serializers.CharField(source='category.name', read_only=True)
    lessons = LessonSerializer(many=True, read_only=True)
    enrollment_count = serializers.IntegerField(read_only=True)
    completion_rate = serializers.FloatField(read_only=True)
    is_enrolled = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = [
            'id', 'title', 'slug', 'description', 'thumbnail',
            'category', 'category_name', 'difficulty_level',
            'estimated_duration', 'is_published', 'is_featured',
            'is_mandatory', 'completion_points', 'lessons',
            'enrollment_count', 'completion_rate', 'is_enrolled',
            'created_at', 'updated_at'
        ]

    def get_is_enrolled(self, obj):
        """Check if current user is enrolled."""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return CourseEnrollment.objects.filter(
                user=request.user,
                course=obj
            ).exists()
        return False


class CourseListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for course list."""

    category_name = serializers.CharField(source='category.name', read_only=True)
    lesson_count = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = [
            'id', 'title', 'slug', 'description', 'thumbnail',
            'category', 'category_name', 'difficulty_level',
            'estimated_duration', 'is_featured', 'is_mandatory',
            'completion_points', 'lesson_count'
        ]

    def get_lesson_count(self, obj):
        return obj.lessons.filter(is_published=True).count()


class CourseEnrollmentSerializer(serializers.ModelSerializer):
    """Serializer for course enrollment."""

    course = CourseListSerializer(read_only=True)
    course_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = CourseEnrollment
        fields = [
            'id', 'course', 'course_id', 'status',
            'progress_percentage', 'enrolled_at',
            'started_at', 'completed_at'
        ]
        read_only_fields = ['status', 'progress_percentage', 'enrolled_at']

    def create(self, validated_data):
        """Create enrollment."""
        from django.utils import timezone

        validated_data['user'] = self.context['request'].user

        # Check if already enrolled
        existing = CourseEnrollment.objects.filter(
            user=validated_data['user'],
            course_id=validated_data['course_id']
        ).first()

        if existing:
            return existing

        enrollment = CourseEnrollment.objects.create(**validated_data)
        enrollment.started_at = timezone.now()
        enrollment.status = 'in_progress'
        enrollment.save()

        return enrollment


class LessonProgressSerializer(serializers.ModelSerializer):
    """Serializer for lesson progress."""

    lesson = LessonSerializer(read_only=True)

    class Meta:
        model = LessonProgress
        fields = [
            'id', 'lesson', 'is_completed', 'time_spent',
            'started_at', 'completed_at'
        ]
