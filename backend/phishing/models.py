"""
Phishing simulation models.
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
import uuid

User = get_user_model()


class PhishingTemplate(models.Model):
    """Template for phishing emails."""

    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    # Email content
    subject = models.CharField(max_length=200)
    from_name = models.CharField(max_length=100)
    from_email = models.EmailField()
    body_html = models.TextField(help_text=_('HTML email body'))
    body_text = models.TextField(help_text=_('Plain text email body'))

    # Template category
    CATEGORY_CHOICES = [
        ('credential_harvesting', _('Credential Harvesting')),
        ('malware', _('Malware')),
        ('ceo_fraud', _('CEO Fraud')),
        ('invoice_scam', _('Invoice Scam')),
        ('gift_card', _('Gift Card Scam')),
        ('urgent_action', _('Urgent Action Required')),
        ('other', _('Other')),
    ]
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='other')

    # Difficulty level
    difficulty = models.CharField(
        max_length=20,
        choices=[
            ('easy', _('Easy')),
            ('medium', _('Medium')),
            ('hard', _('Hard')),
        ],
        default='medium'
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('phishing template')
        verbose_name_plural = _('phishing templates')
        ordering = ['name']

    def __str__(self):
        return self.name


class PhishingCampaign(models.Model):
    """Phishing simulation campaign."""

    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    organization = models.ForeignKey(
        'organizations.Organization',
        on_delete=models.CASCADE,
        related_name='phishing_campaigns'
    )

    template = models.ForeignKey(
        PhishingTemplate,
        on_delete=models.SET_NULL,
        null=True,
        related_name='campaigns'
    )

    # Campaign settings
    STATUS_CHOICES = [
        ('draft', _('Draft')),
        ('scheduled', _('Scheduled')),
        ('running', _('Running')),
        ('completed', _('Completed')),
        ('cancelled', _('Cancelled')),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')

    # Target users (ManyToMany allows selecting specific users)
    target_users = models.ManyToManyField(
        User,
        related_name='phishing_campaigns',
        blank=True
    )

    # Scheduling
    scheduled_start = models.DateTimeField(null=True, blank=True)
    scheduled_end = models.DateTimeField(null=True, blank=True)

    # Landing page URL (where clicked links go)
    landing_page_url = models.URLField(blank=True)

    # Tracking
    emails_sent = models.IntegerField(default=0)

    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_campaigns'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('phishing campaign')
        verbose_name_plural = _('phishing campaigns')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.organization.name}"

    @property
    def click_rate(self):
        """Calculate click rate."""
        if self.emails_sent == 0:
            return 0
        clicks = self.results.filter(clicked=True).count()
        return (clicks / self.emails_sent) * 100

    @property
    def report_rate(self):
        """Calculate report rate."""
        if self.emails_sent == 0:
            return 0
        reports = self.results.filter(reported=True).count()
        return (reports / self.emails_sent) * 100


class PhishingResult(models.Model):
    """Individual result for a phishing campaign."""

    campaign = models.ForeignKey(
        PhishingCampaign,
        on_delete=models.CASCADE,
        related_name='results'
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='phishing_results'
    )

    # Tracking token
    tracking_token = models.UUIDField(default=uuid.uuid4, unique=True)

    # Actions
    email_sent = models.BooleanField(default=False)
    email_opened = models.BooleanField(default=False)
    clicked = models.BooleanField(default=False)
    data_submitted = models.BooleanField(default=False)
    reported = models.BooleanField(default=False)

    # Timestamps
    sent_at = models.DateTimeField(null=True, blank=True)
    opened_at = models.DateTimeField(null=True, blank=True)
    clicked_at = models.DateTimeField(null=True, blank=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    reported_at = models.DateTimeField(null=True, blank=True)

    # IP and User Agent when clicked
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('phishing result')
        verbose_name_plural = _('phishing results')
        unique_together = ['campaign', 'user']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.campaign.name} - {self.user.email}"

    @property
    def outcome(self):
        """Get the outcome status."""
        if self.reported:
            return 'reported'
        elif self.data_submitted:
            return 'compromised'
        elif self.clicked:
            return 'clicked'
        elif self.email_opened:
            return 'opened'
        elif self.email_sent:
            return 'sent'
        return 'pending'
