"""
Utility functions for gamification.
"""


def award_points(user, points, transaction_type, description=''):
    """Award points to a user and update progress."""
    from .models import UserProgress, PointTransaction

    # Get or create user progress
    progress, created = UserProgress.objects.get_or_create(user=user)

    # Add points
    progress.add_points(points)

    # Update streak
    progress.update_streak()

    # Log transaction
    PointTransaction.objects.create(
        user=user,
        points=points,
        transaction_type=transaction_type,
        description=description
    )

    # Check for badge achievements
    check_badge_achievements(user)


def check_badge_achievements(user):
    """Check if user has earned any new badges."""
    from .models import Badge, UserBadge, UserProgress
    from courses.models import CourseEnrollment
    from quizzes.models import QuizAttempt
    from scenarios.models import ScenarioAttempt

    # Get all active badges
    badges = Badge.objects.filter(is_active=True)

    for badge in badges:
        # Skip if already earned
        if UserBadge.objects.filter(user=user, badge=badge).exists():
            continue

        earned = False

        if badge.badge_type == 'course_completion':
            count = CourseEnrollment.objects.filter(
                user=user,
                status='completed'
            ).count()
            earned = count >= badge.required_value

        elif badge.badge_type == 'quiz_master':
            count = QuizAttempt.objects.filter(
                user=user,
                passed=True
            ).count()
            earned = count >= badge.required_value

        elif badge.badge_type == 'phishing_detector':
            from phishing.models import PhishingResult
            count = PhishingResult.objects.filter(
                user=user,
                reported=True
            ).count()
            earned = count >= badge.required_value

        elif badge.badge_type == 'streak_keeper':
            try:
                progress = UserProgress.objects.get(user=user)
                earned = progress.current_streak >= badge.required_value
            except UserProgress.DoesNotExist:
                pass

        elif badge.badge_type == 'scenario_expert':
            count = ScenarioAttempt.objects.filter(
                user=user,
                is_completed=True
            ).count()
            earned = count >= badge.required_value

        if earned:
            # Award badge
            UserBadge.objects.create(user=user, badge=badge)

            # Award bonus points
            try:
                progress = UserProgress.objects.get(user=user)
                progress.add_points(badge.points_reward)
                progress.badges_earned += 1
                progress.save()
            except UserProgress.DoesNotExist:
                pass


def update_leaderboards():
    """Update leaderboards for all organizations."""
    from .models import Leaderboard, UserProgress
    from organizations.models import Organization
    from django.db.models import F
    import datetime

    now = datetime.datetime.now()
    year_month = now.strftime('%Y-%m')
    year_week = now.strftime('%Y-W%W')

    for org in Organization.objects.filter(is_active=True):
        users = org.users.filter(is_active=True)

        # All-time leaderboard
        _update_org_leaderboard(org, users, 'all_time', 'all')

        # Monthly leaderboard
        _update_org_leaderboard(org, users, 'monthly', year_month)

        # Weekly leaderboard
        _update_org_leaderboard(org, users, 'weekly', year_week)


def _update_org_leaderboard(organization, users, timeframe, period):
    """Update leaderboard for specific organization and timeframe."""
    from .models import Leaderboard, UserProgress

    # Get user progress sorted by points
    progress_list = UserProgress.objects.filter(
        user__in=users
    ).select_related('user').order_by('-total_points')

    # Update or create leaderboard entries
    for rank, progress in enumerate(progress_list, start=1):
        Leaderboard.objects.update_or_create(
            organization=organization,
            user=progress.user,
            timeframe=timeframe,
            period=period,
            defaults={
                'rank': rank,
                'total_points': progress.total_points,
                'level': progress.level
            }
        )
