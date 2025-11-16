"""
URL patterns for gamification app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    UserProgressViewSet,
    BadgeViewSet,
    UserBadgeViewSet,
    PointTransactionViewSet,
    LeaderboardViewSet
)

router = DefaultRouter()
router.register(r'progress', UserProgressViewSet, basename='progress')
router.register(r'badges', BadgeViewSet, basename='badge')
router.register(r'user-badges', UserBadgeViewSet, basename='user-badge')
router.register(r'transactions', PointTransactionViewSet, basename='transaction')
router.register(r'leaderboard', LeaderboardViewSet, basename='leaderboard')

app_name = 'gamification'

urlpatterns = [
    path('', include(router.urls)),
]
