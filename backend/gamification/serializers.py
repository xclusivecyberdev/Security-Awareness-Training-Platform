"""
Serializers for gamification.
"""
from rest_framework import serializers
from .models import UserProgress, Badge, UserBadge, PointTransaction, Leaderboard


class UserProgressSerializer(serializers.ModelSerializer):
    """Serializer for user progress."""

    user_email = serializers.CharField(source='user.email', read_only=True)
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)

    class Meta:
        model = UserProgress
        fields = [
            'user', 'user_email', 'user_name', 'total_points',
            'level', 'current_streak', 'longest_streak',
            'badges_earned', 'last_activity_date'
        ]


class BadgeSerializer(serializers.ModelSerializer):
    """Serializer for badge."""

    class Meta:
        model = Badge
        fields = [
            'id', 'name', 'description', 'icon', 'badge_type',
            'required_value', 'points_reward'
        ]


class UserBadgeSerializer(serializers.ModelSerializer):
    """Serializer for user badge."""

    badge = BadgeSerializer(read_only=True)

    class Meta:
        model = UserBadge
        fields = ['id', 'badge', 'earned_at']


class PointTransactionSerializer(serializers.ModelSerializer):
    """Serializer for point transaction."""

    class Meta:
        model = PointTransaction
        fields = [
            'id', 'points', 'transaction_type',
            'description', 'created_at'
        ]


class LeaderboardSerializer(serializers.ModelSerializer):
    """Serializer for leaderboard."""

    user_email = serializers.CharField(source='user.email', read_only=True)
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    user_avatar = serializers.ImageField(source='user.avatar', read_only=True)

    class Meta:
        model = Leaderboard
        fields = [
            'rank', 'user', 'user_email', 'user_name',
            'user_avatar', 'total_points', 'level', 'timeframe'
        ]
