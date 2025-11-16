"""
URL patterns for analytics app.
"""
from django.urls import path

from .views import (
    user_dashboard,
    organization_dashboard,
    training_completion_report,
    user_activity_report
)

app_name = 'analytics'

urlpatterns = [
    path('dashboard/user/', user_dashboard, name='user_dashboard'),
    path('dashboard/organization/', organization_dashboard, name='organization_dashboard'),
    path('reports/training-completion/', training_completion_report, name='training_completion'),
    path('reports/user-activity/', user_activity_report, name='user_activity'),
]
