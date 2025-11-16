"""
Organization models for multi-tenant support.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _


class Organization(models.Model):
    """Organization/Company model."""

    name = models.CharField(max_length=200, unique=True)
    slug = models.SlugField(max_length=200, unique=True)
    logo = models.ImageField(upload_to='organizations/logos/', null=True, blank=True)
    description = models.TextField(blank=True)

    # Contact information
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    website = models.URLField(blank=True)
    address = models.TextField(blank=True)

    # Settings
    is_active = models.BooleanField(default=True)
    max_users = models.IntegerField(default=100, help_text=_('Maximum number of users'))
    enable_phishing_campaigns = models.BooleanField(default=True)

    # Branding
    primary_color = models.CharField(max_length=7, default='#007bff', help_text=_('Primary brand color (hex)'))
    secondary_color = models.CharField(max_length=7, default='#6c757d', help_text=_('Secondary brand color (hex)'))

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('organization')
        verbose_name_plural = _('organizations')
        ordering = ['name']

    def __str__(self):
        return self.name

    @property
    def user_count(self):
        """Get number of users in organization."""
        return self.users.count()

    @property
    def can_add_users(self):
        """Check if organization can add more users."""
        return self.user_count < self.max_users


class OrganizationSettings(models.Model):
    """Additional settings for organizations."""

    organization = models.OneToOneField(
        Organization,
        on_delete=models.CASCADE,
        related_name='settings'
    )

    # Training settings
    require_certificate_completion = models.BooleanField(default=False)
    training_frequency_days = models.IntegerField(default=90, help_text=_('Days between required trainings'))

    # Notification settings
    send_email_notifications = models.BooleanField(default=True)
    send_reminder_emails = models.BooleanField(default=True)
    reminder_days_before = models.IntegerField(default=7)

    # Reporting
    weekly_reports = models.BooleanField(default=False)
    monthly_reports = models.BooleanField(default=True)
    report_recipients = models.TextField(blank=True, help_text=_('Comma-separated email addresses'))

    # Advanced
    custom_domain = models.CharField(max_length=200, blank=True)
    sso_enabled = models.BooleanField(default=False)
    sso_provider = models.CharField(max_length=50, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('organization settings')
        verbose_name_plural = _('organization settings')

    def __str__(self):
        return f"Settings for {self.organization.name}"
