"""
Admin configuration for courses app.
"""
from django.contrib import admin
from .models import Category, Course, Lesson, CourseEnrollment, LessonProgress


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Admin for category model."""
    list_display = ['name', 'slug', 'order']
    prepopulated_fields = {'slug': ('name',)}


class LessonInline(admin.TabularInline):
    """Inline admin for lessons."""
    model = Lesson
    extra = 1
    fields = ['title', 'order', 'content_type', 'is_published']


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    """Admin for course model."""
    list_display = ['title', 'category', 'difficulty_level', 'is_published', 'is_featured', 'created_at']
    list_filter = ['is_published', 'is_featured', 'difficulty_level', 'category']
    search_fields = ['title', 'description']
    prepopulated_fields = {'slug': ('title',)}
    inlines = [LessonInline]


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    """Admin for lesson model."""
    list_display = ['title', 'course', 'content_type', 'order', 'is_published']
    list_filter = ['content_type', 'is_published']
    search_fields = ['title', 'course__title']


@admin.register(CourseEnrollment)
class CourseEnrollmentAdmin(admin.ModelAdmin):
    """Admin for course enrollment model."""
    list_display = ['user', 'course', 'status', 'progress_percentage', 'enrolled_at']
    list_filter = ['status', 'enrolled_at']
    search_fields = ['user__email', 'course__title']
    readonly_fields = ['enrolled_at', 'started_at', 'completed_at']


@admin.register(LessonProgress)
class LessonProgressAdmin(admin.ModelAdmin):
    """Admin for lesson progress model."""
    list_display = ['enrollment', 'lesson', 'is_completed', 'time_spent']
    list_filter = ['is_completed']
    search_fields = ['enrollment__user__email', 'lesson__title']
