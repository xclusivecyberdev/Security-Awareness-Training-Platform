"""
Gamification models for progress tracking and achievements.
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _

User = get_user_model()


class UserProgress(models.Model):
    """User's overall progress and gamification stats."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='progress'
    )

    # Points and levels
    total_points = models.IntegerField(default=0)
    level = models.IntegerField(default=1)

    # Streaks
    current_streak = models.IntegerField(default=0, help_text=_('Days in a row'))
    longest_streak = models.IntegerField(default=0)
    last_activity_date = models.DateField(null=True, blank=True)

    # Badges
    badges_earned = models.IntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('user progress')
        verbose_name_plural = _('user progress')

    def __str__(self):
        return f"{self.user.email} - Level {self.level}"

    def add_points(self, points):
        """Add points and update level."""
        self.total_points += points

        # Level up logic: Level = sqrt(total_points / 100)
        import math
        new_level = max(1, int(math.sqrt(self.total_points / 100)))

        if new_level > self.level:
            self.level = new_level
            # Could trigger level up notification here

        self.save()

    def update_streak(self):
        """Update user's streak."""
        from django.utils import timezone
        today = timezone.now().date()

        if self.last_activity_date:
            days_since = (today - self.last_activity_date).days

            if days_since == 0:
                # Same day, no change
                pass
            elif days_since == 1:
                # Consecutive day
                self.current_streak += 1
                self.last_activity_date = today

                if self.current_streak > self.longest_streak:
                    self.longest_streak = self.current_streak
            else:
                # Streak broken
                self.current_streak = 1
                self.last_activity_date = today
        else:
            # First activity
            self.current_streak = 1
            self.longest_streak = 1
            self.last_activity_date = today

        self.save()


class Badge(models.Model):
    """Achievement badges."""

    name = models.CharField(max_length=100)
    description = models.TextField()
    icon = models.ImageField(upload_to='badges/', null=True, blank=True)

    BADGE_TYPE_CHOICES = [
        ('course_completion', _('Course Completion')),
        ('quiz_master', _('Quiz Master')),
        ('phishing_detector', _('Phishing Detector')),
        ('streak_keeper', _('Streak Keeper')),
        ('scenario_expert', _('Scenario Expert')),
        ('special', _('Special')),
    ]
    badge_type = models.CharField(max_length=50, choices=BADGE_TYPE_CHOICES)

    # Criteria for earning
    required_value = models.IntegerField(
        default=1,
        help_text=_('Number required (e.g., 10 courses, 30 day streak)')
    )

    # Points awarded when earned
    points_reward = models.IntegerField(default=100)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('badge')
        verbose_name_plural = _('badges')
        ordering = ['name']

    def __str__(self):
        return self.name


class UserBadge(models.Model):
    """Badges earned by users."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='earned_badges'
    )

    badge = models.ForeignKey(
        Badge,
        on_delete=models.CASCADE,
        related_name='user_badges'
    )

    earned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('user badge')
        verbose_name_plural = _('user badges')
        unique_together = ['user', 'badge']
        ordering = ['-earned_at']

    def __str__(self):
        return f"{self.user.email} - {self.badge.name}"


class PointTransaction(models.Model):
    """Log of all point transactions."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='point_transactions'
    )

    points = models.IntegerField()

    TRANSACTION_TYPE_CHOICES = [
        ('course_completed', _('Course Completed')),
        ('quiz_passed', _('Quiz Passed')),
        ('lesson_completed', _('Lesson Completed')),
        ('scenario_completed', _('Scenario Completed')),
        ('phishing_reported', _('Phishing Reported')),
        ('phishing_clicked', _('Phishing Clicked (Penalty)')),
        ('badge_earned', _('Badge Earned')),
        ('daily_login', _('Daily Login')),
        ('manual', _('Manual Adjustment')),
    ]
    transaction_type = models.CharField(max_length=50, choices=TRANSACTION_TYPE_CHOICES)

    description = models.CharField(max_length=200, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('point transaction')
        verbose_name_plural = _('point transactions')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.email} - {self.points} points ({self.transaction_type})"


class Leaderboard(models.Model):
    """Leaderboard entries for organizations."""

    organization = models.ForeignKey(
        'organizations.Organization',
        on_delete=models.CASCADE,
        related_name='leaderboard_entries'
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='leaderboard_entries'
    )

    rank = models.IntegerField()
    total_points = models.IntegerField()
    level = models.IntegerField()

    # Timeframe
    TIMEFRAME_CHOICES = [
        ('all_time', _('All Time')),
        ('monthly', _('Monthly')),
        ('weekly', _('Weekly')),
    ]
    timeframe = models.CharField(max_length=20, choices=TIMEFRAME_CHOICES)

    period = models.CharField(max_length=20, help_text=_('YYYY-MM or YYYY-Www'))

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('leaderboard entry')
        verbose_name_plural = _('leaderboard entries')
        unique_together = ['organization', 'user', 'timeframe', 'period']
        ordering = ['rank']

    def __str__(self):
        return f"{self.organization.name} - Rank {self.rank}: {self.user.email}"
