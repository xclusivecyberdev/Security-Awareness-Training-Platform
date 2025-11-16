"""
Admin configuration for phishing app.
"""
from django.contrib import admin
from .models import PhishingTemplate, PhishingCampaign, PhishingResult


@admin.register(PhishingTemplate)
class PhishingTemplateAdmin(admin.ModelAdmin):
    """Admin for phishing template."""
    list_display = ['name', 'category', 'difficulty', 'is_active']
    list_filter = ['category', 'difficulty', 'is_active']
    search_fields = ['name', 'subject']


@admin.register(PhishingCampaign)
class PhishingCampaignAdmin(admin.ModelAdmin):
    """Admin for phishing campaign."""
    list_display = ['name', 'organization', 'status', 'emails_sent', 'created_at']
    list_filter = ['status', 'organization', 'created_at']
    search_fields = ['name', 'organization__name']
    readonly_fields = ['emails_sent', 'created_at', 'updated_at']


@admin.register(PhishingResult)
class PhishingResultAdmin(admin.ModelAdmin):
    """Admin for phishing result."""
    list_display = ['campaign', 'user', 'outcome', 'email_opened', 'clicked', 'reported']
    list_filter = ['email_opened', 'clicked', 'reported', 'campaign']
    search_fields = ['user__email', 'campaign__name']
    readonly_fields = ['tracking_token', 'created_at']
