"""
Admin configuration for organizations app.
"""
from django.contrib import admin
from .models import Organization, OrganizationSettings


class OrganizationSettingsInline(admin.StackedInline):
    """Inline admin for organization settings."""
    model = OrganizationSettings
    can_delete = False


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    """Admin for organization model."""

    list_display = ['name', 'email', 'user_count', 'max_users', 'is_active', 'created_at']
    list_filter = ['is_active', 'enable_phishing_campaigns', 'created_at']
    search_fields = ['name', 'email', 'slug']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['user_count', 'created_at', 'updated_at']
    inlines = [OrganizationSettingsInline]

    fieldsets = (
        (None, {
            'fields': ('name', 'slug', 'logo', 'description')
        }),
        ('Contact Information', {
            'fields': ('email', 'phone', 'website', 'address')
        }),
        ('Settings', {
            'fields': ('is_active', 'max_users', 'enable_phishing_campaigns')
        }),
        ('Branding', {
            'fields': ('primary_color', 'secondary_color')
        }),
        ('Statistics', {
            'fields': ('user_count',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )
