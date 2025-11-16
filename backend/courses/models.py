"""
Course and content models.
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _

User = get_user_model()


class Category(models.Model):
    """Course category model."""

    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True, help_text=_('Icon class name'))
    order = models.IntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('category')
        verbose_name_plural = _('categories')
        ordering = ['order', 'name']

    def __str__(self):
        return self.name


class Course(models.Model):
    """Training course model."""

    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    thumbnail = models.ImageField(upload_to='courses/thumbnails/', null=True, blank=True)

    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        related_name='courses'
    )

    # Content
    difficulty_level = models.CharField(
        max_length=20,
        choices=[
            ('beginner', _('Beginner')),
            ('intermediate', _('Intermediate')),
            ('advanced', _('Advanced')),
        ],
        default='beginner'
    )

    estimated_duration = models.IntegerField(
        help_text=_('Estimated duration in minutes'),
        default=30
    )

    # Settings
    is_published = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    is_mandatory = models.BooleanField(default=False)

    # Points for gamification
    completion_points = models.IntegerField(default=100)

    # Organization (null means available to all)
    organization = models.ForeignKey(
        'organizations.Organization',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='courses'
    )

    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_courses'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('course')
        verbose_name_plural = _('courses')
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    @property
    def enrollment_count(self):
        """Get number of enrollments."""
        return self.enrollments.count()

    @property
    def completion_rate(self):
        """Calculate completion rate."""
        total = self.enrollments.count()
        if total == 0:
            return 0
        completed = self.enrollments.filter(status='completed').count()
        return (completed / total) * 100


class Lesson(models.Model):
    """Lesson within a course."""

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='lessons'
    )

    title = models.CharField(max_length=200)
    order = models.IntegerField(default=0)

    # Content types
    CONTENT_TYPE_CHOICES = [
        ('text', _('Text')),
        ('video', _('Video')),
        ('interactive', _('Interactive')),
        ('quiz', _('Quiz')),
    ]
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPE_CHOICES, default='text')

    # Text content
    content = models.TextField(blank=True)

    # Video content
    video_url = models.URLField(blank=True, help_text=_('YouTube, Vimeo, or direct video URL'))
    video_duration = models.IntegerField(null=True, blank=True, help_text=_('Duration in seconds'))

    # File attachments
    attachment = models.FileField(upload_to='courses/attachments/', null=True, blank=True)

    # Quiz reference
    quiz = models.ForeignKey(
        'quizzes.Quiz',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='lessons'
    )

    is_published = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('lesson')
        verbose_name_plural = _('lessons')
        ordering = ['order']

    def __str__(self):
        return f"{self.course.title} - {self.title}"


class CourseEnrollment(models.Model):
    """User enrollment in a course."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='enrollments'
    )

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='enrollments'
    )

    STATUS_CHOICES = [
        ('enrolled', _('Enrolled')),
        ('in_progress', _('In Progress')),
        ('completed', _('Completed')),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='enrolled')

    progress_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    enrolled_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = _('course enrollment')
        verbose_name_plural = _('course enrollments')
        unique_together = ['user', 'course']
        ordering = ['-enrolled_at']

    def __str__(self):
        return f"{self.user.email} - {self.course.title}"


class LessonProgress(models.Model):
    """User progress in a lesson."""

    enrollment = models.ForeignKey(
        CourseEnrollment,
        on_delete=models.CASCADE,
        related_name='lesson_progress'
    )

    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name='user_progress'
    )

    is_completed = models.BooleanField(default=False)
    time_spent = models.IntegerField(default=0, help_text=_('Time spent in seconds'))

    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = _('lesson progress')
        verbose_name_plural = _('lesson progress')
        unique_together = ['enrollment', 'lesson']

    def __str__(self):
        return f"{self.enrollment.user.email} - {self.lesson.title}"
