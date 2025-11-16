"""
URL patterns for phishing app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    PhishingTemplateViewSet,
    PhishingCampaignViewSet,
    track_email_open,
    track_link_click,
    report_phishing
)

router = DefaultRouter()
router.register(r'templates', PhishingTemplateViewSet, basename='template')
router.register(r'campaigns', PhishingCampaignViewSet, basename='campaign')

app_name = 'phishing'

urlpatterns = [
    path('', include(router.urls)),
    path('track/<uuid:token>/', track_email_open, name='track_open'),
    path('click/<uuid:token>/', track_link_click, name='track_click'),
    path('report/<uuid:token>/', report_phishing, name='report'),
]
