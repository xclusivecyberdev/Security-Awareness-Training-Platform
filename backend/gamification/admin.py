"""
Admin configuration for gamification app.
"""
from django.contrib import admin
from .models import UserProgress, Badge, UserBadge, PointTransaction, Leaderboard


@admin.register(UserProgress)
class UserProgressAdmin(admin.ModelAdmin):
    """Admin for user progress."""
    list_display = ['user', 'total_points', 'level', 'current_streak', 'badges_earned']
    list_filter = ['level']
    search_fields = ['user__email']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Badge)
class BadgeAdmin(admin.ModelAdmin):
    """Admin for badge."""
    list_display = ['name', 'badge_type', 'required_value', 'points_reward', 'is_active']
    list_filter = ['badge_type', 'is_active']
    search_fields = ['name']


@admin.register(UserBadge)
class UserBadgeAdmin(admin.ModelAdmin):
    """Admin for user badge."""
    list_display = ['user', 'badge', 'earned_at']
    list_filter = ['badge', 'earned_at']
    search_fields = ['user__email', 'badge__name']
    readonly_fields = ['earned_at']


@admin.register(PointTransaction)
class PointTransactionAdmin(admin.ModelAdmin):
    """Admin for point transaction."""
    list_display = ['user', 'points', 'transaction_type', 'created_at']
    list_filter = ['transaction_type', 'created_at']
    search_fields = ['user__email', 'description']
    readonly_fields = ['created_at']


@admin.register(Leaderboard)
class LeaderboardAdmin(admin.ModelAdmin):
    """Admin for leaderboard."""
    list_display = ['organization', 'rank', 'user', 'total_points', 'level', 'timeframe']
    list_filter = ['organization', 'timeframe']
    search_fields = ['user__email']
