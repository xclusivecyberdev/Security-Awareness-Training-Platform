"""
Celery tasks for phishing campaigns.
"""
from celery import shared_task
from django.utils import timezone
from django.core.mail import send_mail
from django.template import Template, Context


@shared_task
def send_campaign_emails(campaign_id):
    """Send phishing emails for a campaign."""
    from .models import PhishingCampaign, PhishingResult

    try:
        campaign = PhishingCampaign.objects.get(id=campaign_id)
    except PhishingCampaign.DoesNotExist:
        return

    # Update status
    campaign.status = 'running'
    campaign.save()

    # Get target users
    users = campaign.target_users.all()
    if not users:
        # If no specific users, target all users in organization
        users = campaign.organization.users.filter(is_active=True)

    template = campaign.template

    for user in users:
        # Create result record
        result, created = PhishingResult.objects.get_or_create(
            campaign=campaign,
            user=user,
            defaults={
                'email_sent': True,
                'sent_at': timezone.now()
            }
        )

        if not created:
            continue

        # Personalize email content
        context = Context({
            'user': user,
            'tracking_token': result.tracking_token,
            'tracking_url': f'/api/phishing/track/{result.tracking_token}/',
            'click_url': f'/api/phishing/click/{result.tracking_token}/',
        })

        body_html = Template(template.body_html).render(context)
        body_text = Template(template.body_text).render(context)

        # Send email
        try:
            send_mail(
                subject=template.subject,
                message=body_text,
                from_email=f'{template.from_name} <{template.from_email}>',
                recipient_list=[user.email],
                html_message=body_html,
                fail_silently=False,
            )

            campaign.emails_sent += 1
            campaign.save()

        except Exception as e:
            print(f"Error sending email to {user.email}: {e}")

    # Mark campaign as completed
    campaign.status = 'completed'
    campaign.save()
