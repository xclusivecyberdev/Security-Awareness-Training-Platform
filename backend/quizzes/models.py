"""
Quiz and question models.
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
import json

User = get_user_model()


class Quiz(models.Model):
    """Quiz model."""

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    # Settings
    passing_score = models.IntegerField(default=70, help_text=_('Passing score percentage'))
    time_limit = models.IntegerField(
        null=True,
        blank=True,
        help_text=_('Time limit in minutes (null for unlimited)')
    )
    max_attempts = models.IntegerField(
        default=3,
        help_text=_('Maximum number of attempts (0 for unlimited)')
    )
    randomize_questions = models.BooleanField(default=False)
    show_correct_answers = models.BooleanField(default=True)

    # Points
    completion_points = models.IntegerField(default=50)

    # Organization
    organization = models.ForeignKey(
        'organizations.Organization',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='quizzes'
    )

    is_published = models.BooleanField(default=False)

    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_quizzes'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('quiz')
        verbose_name_plural = _('quizzes')
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class Question(models.Model):
    """Question model."""

    quiz = models.ForeignKey(
        Quiz,
        on_delete=models.CASCADE,
        related_name='questions'
    )

    QUESTION_TYPE_CHOICES = [
        ('multiple_choice', _('Multiple Choice')),
        ('multiple_select', _('Multiple Select')),
        ('true_false', _('True/False')),
        ('short_answer', _('Short Answer')),
    ]

    question_type = models.CharField(max_length=20, choices=QUESTION_TYPE_CHOICES)
    question_text = models.TextField()
    explanation = models.TextField(
        blank=True,
        help_text=_('Explanation shown after answering')
    )

    # For ordering
    order = models.IntegerField(default=0)

    # Points for this question
    points = models.IntegerField(default=1)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('question')
        verbose_name_plural = _('questions')
        ordering = ['order']

    def __str__(self):
        return f"{self.quiz.title} - Q{self.order}"


class Answer(models.Model):
    """Answer option for a question."""

    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name='answers'
    )

    answer_text = models.TextField()
    is_correct = models.BooleanField(default=False)
    order = models.IntegerField(default=0)

    class Meta:
        verbose_name = _('answer')
        verbose_name_plural = _('answers')
        ordering = ['order']

    def __str__(self):
        return f"{self.question} - {self.answer_text[:50]}"


class QuizAttempt(models.Model):
    """User's attempt at a quiz."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='quiz_attempts'
    )

    quiz = models.ForeignKey(
        Quiz,
        on_delete=models.CASCADE,
        related_name='attempts'
    )

    # Results
    score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    passed = models.BooleanField(default=False)

    # Timestamps
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    # Time spent in seconds
    time_spent = models.IntegerField(null=True, blank=True)

    class Meta:
        verbose_name = _('quiz attempt')
        verbose_name_plural = _('quiz attempts')
        ordering = ['-started_at']

    def __str__(self):
        return f"{self.user.email} - {self.quiz.title} - {self.score}%"

    @property
    def is_completed(self):
        """Check if attempt is completed."""
        return self.completed_at is not None


class QuestionResponse(models.Model):
    """User's response to a question."""

    attempt = models.ForeignKey(
        QuizAttempt,
        on_delete=models.CASCADE,
        related_name='responses'
    )

    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name='responses'
    )

    # For multiple choice/select - store selected answer IDs as JSON
    selected_answers = models.JSONField(default=list)

    # For short answer
    text_response = models.TextField(blank=True)

    # Result
    is_correct = models.BooleanField(default=False)
    points_earned = models.IntegerField(default=0)

    answered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('question response')
        verbose_name_plural = _('question responses')
        unique_together = ['attempt', 'question']

    def __str__(self):
        return f"{self.attempt.user.email} - Q{self.question.order}"

    def check_answer(self):
        """Check if the answer is correct."""
        question = self.question

        if question.question_type in ['multiple_choice', 'true_false']:
            # Single correct answer
            correct_answer = question.answers.filter(is_correct=True).first()
            if correct_answer and self.selected_answers:
                self.is_correct = correct_answer.id in self.selected_answers
            else:
                self.is_correct = False

        elif question.question_type == 'multiple_select':
            # Multiple correct answers
            correct_answer_ids = set(
                question.answers.filter(is_correct=True).values_list('id', flat=True)
            )
            selected_ids = set(self.selected_answers)
            self.is_correct = correct_answer_ids == selected_ids

        elif question.question_type == 'short_answer':
            # Manual grading required - for now mark as incorrect
            self.is_correct = False

        if self.is_correct:
            self.points_earned = question.points
        else:
            self.points_earned = 0

        self.save()
