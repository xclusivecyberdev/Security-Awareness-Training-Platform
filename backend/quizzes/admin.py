"""
Admin configuration for quizzes app.
"""
from django.contrib import admin
from .models import Quiz, Question, Answer, QuizAttempt, QuestionResponse


class AnswerInline(admin.TabularInline):
    """Inline admin for answers."""
    model = Answer
    extra = 2


class QuestionInline(admin.TabularInline):
    """Inline admin for questions."""
    model = Question
    extra = 1
    fields = ['question_type', 'question_text', 'order', 'points']


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    """Admin for quiz model."""
    list_display = ['title', 'passing_score', 'time_limit', 'is_published', 'created_at']
    list_filter = ['is_published', 'created_at']
    search_fields = ['title', 'description']
    inlines = [QuestionInline]


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    """Admin for question model."""
    list_display = ['quiz', 'question_type', 'question_text', 'order', 'points']
    list_filter = ['question_type', 'quiz']
    search_fields = ['question_text']
    inlines = [AnswerInline]


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    """Admin for answer model."""
    list_display = ['question', 'answer_text', 'is_correct', 'order']
    list_filter = ['is_correct']


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    """Admin for quiz attempt model."""
    list_display = ['user', 'quiz', 'score', 'passed', 'started_at', 'completed_at']
    list_filter = ['passed', 'quiz', 'started_at']
    search_fields = ['user__email', 'quiz__title']
    readonly_fields = ['started_at', 'completed_at']


@admin.register(QuestionResponse)
class QuestionResponseAdmin(admin.ModelAdmin):
    """Admin for question response model."""
    list_display = ['attempt', 'question', 'is_correct', 'points_earned']
    list_filter = ['is_correct']
