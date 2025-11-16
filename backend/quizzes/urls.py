"""
URL patterns for quizzes app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import QuizViewSet, QuizAttemptViewSet

router = DefaultRouter()
router.register(r'quizzes', QuizViewSet, basename='quiz')
router.register(r'attempts', QuizAttemptViewSet, basename='attempt')

app_name = 'quizzes'

urlpatterns = [
    path('', include(router.urls)),
]
