"""
Interactive scenario models.
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _

User = get_user_model()


class Scenario(models.Model):
    """Interactive training scenario."""

    title = models.CharField(max_length=200)
    description = models.TextField()
    thumbnail = models.ImageField(upload_to='scenarios/', null=True, blank=True)

    SCENARIO_TYPE_CHOICES = [
        ('social_engineering', _('Social Engineering')),
        ('password_security', _('Password Security')),
        ('data_protection', _('Data Protection')),
        ('email_security', _('Email Security')),
        ('physical_security', _('Physical Security')),
        ('incident_response', _('Incident Response')),
    ]
    scenario_type = models.CharField(max_length=50, choices=SCENARIO_TYPE_CHOICES)

    difficulty_level = models.CharField(
        max_length=20,
        choices=[
            ('beginner', _('Beginner')),
            ('intermediate', _('Intermediate')),
            ('advanced', _('Advanced')),
        ],
        default='beginner'
    )

    # Points awarded for completion
    completion_points = models.IntegerField(default=75)

    is_published = models.BooleanField(default=False)

    organization = models.ForeignKey(
        'organizations.Organization',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='scenarios'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('scenario')
        verbose_name_plural = _('scenarios')
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class ScenarioStep(models.Model):
    """Individual step in a scenario."""

    scenario = models.ForeignKey(
        Scenario,
        on_delete=models.CASCADE,
        related_name='steps'
    )

    title = models.CharField(max_length=200)
    description = models.TextField()
    order = models.IntegerField(default=0)

    # Media
    image = models.ImageField(upload_to='scenarios/steps/', null=True, blank=True)
    video_url = models.URLField(blank=True)

    class Meta:
        verbose_name = _('scenario step')
        verbose_name_plural = _('scenario steps')
        ordering = ['order']

    def __str__(self):
        return f"{self.scenario.title} - Step {self.order}"


class ScenarioChoice(models.Model):
    """Choice/decision point in a scenario step."""

    step = models.ForeignKey(
        ScenarioStep,
        on_delete=models.CASCADE,
        related_name='choices'
    )

    choice_text = models.TextField()
    order = models.IntegerField(default=0)

    # Is this the correct/best choice?
    is_correct = models.BooleanField(default=False)

    # Feedback shown after selection
    feedback = models.TextField()

    # Next step (null if this ends the scenario)
    next_step = models.ForeignKey(
        ScenarioStep,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='previous_choices'
    )

    class Meta:
        verbose_name = _('scenario choice')
        verbose_name_plural = _('scenario choices')
        ordering = ['order']

    def __str__(self):
        return f"{self.step} - {self.choice_text[:50]}"


class ScenarioAttempt(models.Model):
    """User's attempt at completing a scenario."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='scenario_attempts'
    )

    scenario = models.ForeignKey(
        Scenario,
        on_delete=models.CASCADE,
        related_name='attempts'
    )

    current_step = models.ForeignKey(
        ScenarioStep,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    # Track correct choices
    correct_choices = models.IntegerField(default=0)
    total_choices = models.IntegerField(default=0)

    # Completion
    is_completed = models.BooleanField(default=False)
    score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)

    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = _('scenario attempt')
        verbose_name_plural = _('scenario attempts')
        ordering = ['-started_at']

    def __str__(self):
        return f"{self.user.email} - {self.scenario.title}"


class ScenarioResponse(models.Model):
    """User's response to a scenario choice."""

    attempt = models.ForeignKey(
        ScenarioAttempt,
        on_delete=models.CASCADE,
        related_name='responses'
    )

    step = models.ForeignKey(
        ScenarioStep,
        on_delete=models.CASCADE
    )

    choice = models.ForeignKey(
        ScenarioChoice,
        on_delete=models.CASCADE
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('scenario response')
        verbose_name_plural = _('scenario responses')
        ordering = ['created_at']

    def __str__(self):
        return f"{self.attempt} - {self.step}"
