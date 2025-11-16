"""
Serializers for phishing campaigns.
"""
from rest_framework import serializers
from .models import PhishingTemplate, PhishingCampaign, PhishingResult


class PhishingTemplateSerializer(serializers.ModelSerializer):
    """Serializer for phishing template."""

    class Meta:
        model = PhishingTemplate
        fields = [
            'id', 'name', 'description', 'subject', 'from_name',
            'from_email', 'category', 'difficulty', 'is_active'
        ]


class PhishingResultSerializer(serializers.ModelSerializer):
    """Serializer for phishing result."""

    user_email = serializers.CharField(source='user.email', read_only=True)
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    outcome = serializers.CharField(read_only=True)

    class Meta:
        model = PhishingResult
        fields = [
            'id', 'user', 'user_email', 'user_name',
            'email_sent', 'email_opened', 'clicked',
            'data_submitted', 'reported', 'outcome',
            'sent_at', 'opened_at', 'clicked_at',
            'submitted_at', 'reported_at'
        ]


class PhishingCampaignSerializer(serializers.ModelSerializer):
    """Serializer for phishing campaign."""

    template_name = serializers.CharField(source='template.name', read_only=True)
    organization_name = serializers.CharField(source='organization.name', read_only=True)
    click_rate = serializers.FloatField(read_only=True)
    report_rate = serializers.FloatField(read_only=True)
    results = PhishingResultSerializer(many=True, read_only=True)

    class Meta:
        model = PhishingCampaign
        fields = [
            'id', 'name', 'description', 'organization',
            'organization_name', 'template', 'template_name',
            'status', 'scheduled_start', 'scheduled_end',
            'landing_page_url', 'emails_sent', 'click_rate',
            'report_rate', 'results', 'created_at'
        ]
        read_only_fields = ['emails_sent', 'status']


class PhishingCampaignCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating phishing campaigns."""

    target_user_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False
    )

    class Meta:
        model = PhishingCampaign
        fields = [
            'name', 'description', 'template', 'scheduled_start',
            'scheduled_end', 'landing_page_url', 'target_user_ids'
        ]

    def create(self, validated_data):
        """Create campaign with target users."""
        target_user_ids = validated_data.pop('target_user_ids', [])
        validated_data['organization'] = self.context['request'].user.organization
        validated_data['created_by'] = self.context['request'].user

        campaign = PhishingCampaign.objects.create(**validated_data)

        if target_user_ids:
            from django.contrib.auth import get_user_model
            User = get_user_model()
            users = User.objects.filter(id__in=target_user_ids)
            campaign.target_users.set(users)

        return campaign
