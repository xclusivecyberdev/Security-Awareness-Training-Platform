"""
URL patterns for organizations app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import OrganizationViewSet

router = DefaultRouter()
router.register(r'', OrganizationViewSet, basename='organization')

app_name = 'organizations'

urlpatterns = [
    path('', include(router.urls)),
]
