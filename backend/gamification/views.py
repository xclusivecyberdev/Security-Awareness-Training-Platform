"""
Views for gamification.
"""
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action, api_view
from rest_framework.response import Response

from .models import UserProgress, Badge, UserBadge, PointTransaction, Leaderboard
from .serializers import (
    UserProgressSerializer,
    BadgeSerializer,
    UserBadgeSerializer,
    PointTransactionSerializer,
    LeaderboardSerializer
)


class UserProgressViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for user progress."""

    serializer_class = UserProgressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Get progress for current user."""
        return UserProgress.objects.filter(user=self.request.user)

    @action(detail=False, methods=['get'])
    def me(self, request):
        """Get current user's progress."""
        progress, created = UserProgress.objects.get_or_create(user=request.user)
        serializer = UserProgressSerializer(progress)
        return Response(serializer.data)


class BadgeViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for badges."""

    queryset = Badge.objects.filter(is_active=True)
    serializer_class = BadgeSerializer
    permission_classes = [permissions.IsAuthenticated]


class UserBadgeViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for user badges."""

    serializer_class = UserBadgeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Get badges for current user."""
        return UserBadge.objects.filter(user=self.request.user)


class PointTransactionViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for point transactions."""

    serializer_class = PointTransactionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Get transactions for current user."""
        return PointTransaction.objects.filter(user=self.request.user)


class LeaderboardViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for leaderboards."""

    serializer_class = LeaderboardSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Get leaderboard for user's organization."""
        user = self.request.user
        timeframe = self.request.query_params.get('timeframe', 'all_time')

        if not user.organization:
            return Leaderboard.objects.none()

        return Leaderboard.objects.filter(
            organization=user.organization,
            timeframe=timeframe
        ).order_by('rank')[:100]  # Top 100
