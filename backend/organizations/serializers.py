"""
Serializers for organizations.
"""
from rest_framework import serializers
from .models import Organization, OrganizationSettings


class OrganizationSettingsSerializer(serializers.ModelSerializer):
    """Serializer for organization settings."""

    class Meta:
        model = OrganizationSettings
        exclude = ['organization']


class OrganizationSerializer(serializers.ModelSerializer):
    """Serializer for organization model."""

    user_count = serializers.IntegerField(read_only=True)
    can_add_users = serializers.BooleanField(read_only=True)
    settings = OrganizationSettingsSerializer(read_only=True)

    class Meta:
        model = Organization
        fields = [
            'id', 'name', 'slug', 'logo', 'description',
            'email', 'phone', 'website', 'address',
            'is_active', 'max_users', 'enable_phishing_campaigns',
            'primary_color', 'secondary_color',
            'user_count', 'can_add_users', 'settings',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'slug', 'created_at', 'updated_at']


class OrganizationCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating organizations."""

    class Meta:
        model = Organization
        fields = [
            'name', 'logo', 'description', 'email', 'phone',
            'website', 'address', 'max_users', 'enable_phishing_campaigns',
            'primary_color', 'secondary_color'
        ]

    def create(self, validated_data):
        """Create organization and default settings."""
        from django.utils.text import slugify

        # Create slug from name
        validated_data['slug'] = slugify(validated_data['name'])

        organization = Organization.objects.create(**validated_data)

        # Create default settings
        OrganizationSettings.objects.create(organization=organization)

        return organization
