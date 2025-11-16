"""
Views for phishing campaigns.
"""
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from django.utils import timezone
from django.shortcuts import get_object_or_404

from organizations.permissions import IsOrganizationAdmin
from .models import PhishingTemplate, PhishingCampaign, PhishingResult
from .serializers import (
    PhishingTemplateSerializer,
    PhishingCampaignSerializer,
    PhishingCampaignCreateSerializer,
    PhishingResultSerializer
)


class PhishingTemplateViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for phishing templates."""

    queryset = PhishingTemplate.objects.filter(is_active=True)
    serializer_class = PhishingTemplateSerializer
    permission_classes = [permissions.IsAuthenticated, IsOrganizationAdmin]


class PhishingCampaignViewSet(viewsets.ModelViewSet):
    """ViewSet for phishing campaigns."""

    queryset = PhishingCampaign.objects.all()
    permission_classes = [permissions.IsAuthenticated, IsOrganizationAdmin]

    def get_serializer_class(self):
        """Return appropriate serializer class."""
        if self.action == 'create':
            return PhishingCampaignCreateSerializer
        return PhishingCampaignSerializer

    def get_queryset(self):
        """Filter campaigns by organization."""
        user = self.request.user
        if user.is_superuser:
            return PhishingCampaign.objects.all()
        return PhishingCampaign.objects.filter(organization=user.organization)

    @action(detail=True, methods=['post'])
    def launch(self, request, pk=None):
        """Launch a phishing campaign."""
        campaign = self.get_object()

        if campaign.status != 'draft':
            return Response(
                {'error': 'Campaign must be in draft status to launch.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Update status
        campaign.status = 'scheduled'
        if not campaign.scheduled_start:
            campaign.scheduled_start = timezone.now()
        campaign.save()

        # Send emails (async task)
        from .tasks import send_campaign_emails
        send_campaign_emails.delay(campaign.id)

        return Response({'message': 'Campaign launched successfully.'})

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel a running campaign."""
        campaign = self.get_object()

        if campaign.status == 'completed':
            return Response(
                {'error': 'Cannot cancel completed campaign.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        campaign.status = 'cancelled'
        campaign.save()

        return Response({'message': 'Campaign cancelled successfully.'})

    @action(detail=True, methods=['get'])
    def report(self, request, pk=None):
        """Get campaign report."""
        campaign = self.get_object()

        results = campaign.results.all()
        total = results.count()

        return Response({
            'campaign': PhishingCampaignSerializer(campaign).data,
            'statistics': {
                'total_sent': campaign.emails_sent,
                'opened': results.filter(email_opened=True).count(),
                'clicked': results.filter(clicked=True).count(),
                'data_submitted': results.filter(data_submitted=True).count(),
                'reported': results.filter(reported=True).count(),
                'click_rate': campaign.click_rate,
                'report_rate': campaign.report_rate,
            }
        })


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def track_email_open(request, token):
    """Track email open (via tracking pixel)."""
    try:
        result = PhishingResult.objects.get(tracking_token=token)
        if not result.email_opened:
            result.email_opened = True
            result.opened_at = timezone.now()
            result.save()
    except PhishingResult.DoesNotExist:
        pass

    # Return 1x1 transparent pixel
    from django.http import HttpResponse
    pixel = b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\xff\xff\xff\x00\x00\x00\x21\xf9\x04\x01\x00\x00\x00\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02\x44\x01\x00\x3b'
    return HttpResponse(pixel, content_type='image/gif')


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def track_link_click(request, token):
    """Track link click and show awareness page."""
    try:
        result = PhishingResult.objects.get(tracking_token=token)
        if not result.clicked:
            result.clicked = True
            result.clicked_at = timezone.now()
            result.ip_address = request.META.get('REMOTE_ADDR')
            result.user_agent = request.META.get('HTTP_USER_AGENT', '')
            result.save()

            # Award points for reporting (negative for clicking)
            from gamification.utils import award_points
            award_points(result.user, -20, 'phishing_clicked')

    except PhishingResult.DoesNotExist:
        pass

    return Response({
        'message': 'This was a simulated phishing email!',
        'details': 'You clicked on a link in a phishing simulation. In a real attack, your data could have been compromised. Please be more careful with suspicious emails.'
    })


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def report_phishing(request, token):
    """Report a phishing email."""
    try:
        result = PhishingResult.objects.get(tracking_token=token)
        if not result.reported:
            result.reported = True
            result.reported_at = timezone.now()
            result.save()

            # Award points for reporting
            from gamification.utils import award_points
            award_points(result.user, 50, 'phishing_reported')

        return Response({'message': 'Thank you for reporting this phishing email!'})
    except PhishingResult.DoesNotExist:
        return Response(
            {'error': 'Invalid tracking token.'},
            status=status.HTTP_404_NOT_FOUND
        )
