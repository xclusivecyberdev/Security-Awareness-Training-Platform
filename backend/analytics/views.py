"""
Analytics and reporting views.
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Count, Avg, Q
from django.utils import timezone
from datetime import timedelta

from organizations.permissions import IsOrganizationAdmin


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_dashboard(request):
    """Get dashboard data for current user."""
    user = request.user

    from courses.models import CourseEnrollment
    from quizzes.models import QuizAttempt
    from certificates.models import Certificate
    from gamification.models import UserProgress

    # Get user progress
    try:
        progress = UserProgress.objects.get(user=user)
        user_stats = {
            'total_points': progress.total_points,
            'level': progress.level,
            'current_streak': progress.current_streak,
            'badges_earned': progress.badges_earned
        }
    except UserProgress.DoesNotExist:
        user_stats = {
            'total_points': 0,
            'level': 1,
            'current_streak': 0,
            'badges_earned': 0
        }

    # Course stats
    total_enrollments = CourseEnrollment.objects.filter(user=user).count()
    completed_courses = CourseEnrollment.objects.filter(user=user, status='completed').count()
    in_progress_courses = CourseEnrollment.objects.filter(user=user, status='in_progress').count()

    # Quiz stats
    total_quizzes = QuizAttempt.objects.filter(user=user, completed_at__isnull=False).count()
    passed_quizzes = QuizAttempt.objects.filter(user=user, passed=True).count()
    avg_quiz_score = QuizAttempt.objects.filter(
        user=user,
        completed_at__isnull=False
    ).aggregate(Avg('score'))['score__avg'] or 0

    # Certificates
    certificates = Certificate.objects.filter(user=user, is_valid=True).count()

    # Recent activity
    recent_enrollments = CourseEnrollment.objects.filter(
        user=user
    ).order_by('-enrolled_at')[:5]

    return Response({
        'user_stats': user_stats,
        'courses': {
            'total': total_enrollments,
            'completed': completed_courses,
            'in_progress': in_progress_courses,
            'completion_rate': (completed_courses / total_enrollments * 100) if total_enrollments > 0 else 0
        },
        'quizzes': {
            'total': total_quizzes,
            'passed': passed_quizzes,
            'average_score': round(avg_quiz_score, 2)
        },
        'certificates': certificates,
        'recent_activity': [
            {
                'course': e.course.title,
                'status': e.status,
                'progress': float(e.progress_percentage),
                'enrolled_at': e.enrolled_at
            }
            for e in recent_enrollments
        ]
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsOrganizationAdmin])
def organization_dashboard(request):
    """Get dashboard data for organization admin."""
    user = request.user

    if not user.organization:
        return Response({'error': 'User has no organization.'}, status=400)

    org = user.organization

    from courses.models import CourseEnrollment
    from quizzes.models import QuizAttempt
    from phishing.models import PhishingCampaign, PhishingResult
    from certificates.models import Certificate
    from gamification.models import UserProgress

    # User stats
    total_users = org.users.count()
    active_users = org.users.filter(is_active=True).count()

    # Last 30 days activity
    thirty_days_ago = timezone.now() - timedelta(days=30)
    recent_active_users = org.users.filter(
        last_login_at__gte=thirty_days_ago
    ).count()

    # Course stats
    total_enrollments = CourseEnrollment.objects.filter(user__organization=org).count()
    completed_enrollments = CourseEnrollment.objects.filter(
        user__organization=org,
        status='completed'
    ).count()

    # Quiz stats
    total_quiz_attempts = QuizAttempt.objects.filter(
        user__organization=org,
        completed_at__isnull=False
    ).count()
    passed_quizzes = QuizAttempt.objects.filter(
        user__organization=org,
        passed=True
    ).count()
    avg_quiz_score = QuizAttempt.objects.filter(
        user__organization=org,
        completed_at__isnull=False
    ).aggregate(Avg('score'))['score__avg'] or 0

    # Phishing campaign stats
    total_campaigns = PhishingCampaign.objects.filter(organization=org).count()
    active_campaigns = PhishingCampaign.objects.filter(
        organization=org,
        status='running'
    ).count()

    phishing_results = PhishingResult.objects.filter(campaign__organization=org)
    total_phishing_emails = phishing_results.count()
    phishing_clicked = phishing_results.filter(clicked=True).count()
    phishing_reported = phishing_results.filter(reported=True).count()

    # Certificate stats
    total_certificates = Certificate.objects.filter(
        user__organization=org,
        is_valid=True
    ).count()

    # Top performers
    top_performers = UserProgress.objects.filter(
        user__organization=org
    ).select_related('user').order_by('-total_points')[:10]

    return Response({
        'users': {
            'total': total_users,
            'active': active_users,
            'recent_active': recent_active_users
        },
        'courses': {
            'total_enrollments': total_enrollments,
            'completed': completed_enrollments,
            'completion_rate': (completed_enrollments / total_enrollments * 100) if total_enrollments > 0 else 0
        },
        'quizzes': {
            'total_attempts': total_quiz_attempts,
            'passed': passed_quizzes,
            'average_score': round(avg_quiz_score, 2),
            'pass_rate': (passed_quizzes / total_quiz_attempts * 100) if total_quiz_attempts > 0 else 0
        },
        'phishing': {
            'total_campaigns': total_campaigns,
            'active_campaigns': active_campaigns,
            'emails_sent': total_phishing_emails,
            'clicked': phishing_clicked,
            'reported': phishing_reported,
            'click_rate': (phishing_clicked / total_phishing_emails * 100) if total_phishing_emails > 0 else 0,
            'report_rate': (phishing_reported / total_phishing_emails * 100) if total_phishing_emails > 0 else 0
        },
        'certificates': total_certificates,
        'top_performers': [
            {
                'user': p.user.get_full_name(),
                'email': p.user.email,
                'points': p.total_points,
                'level': p.level
            }
            for p in top_performers
        ]
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsOrganizationAdmin])
def training_completion_report(request):
    """Get detailed training completion report."""
    user = request.user

    if not user.organization:
        return Response({'error': 'User has no organization.'}, status=400)

    org = user.organization

    from courses.models import Course, CourseEnrollment

    # Get all courses for the organization
    courses = Course.objects.filter(
        Q(organization=org) | Q(organization__isnull=True),
        is_published=True
    )

    report_data = []

    for course in courses:
        enrollments = CourseEnrollment.objects.filter(
            course=course,
            user__organization=org
        )

        total = enrollments.count()
        completed = enrollments.filter(status='completed').count()

        report_data.append({
            'course_id': course.id,
            'course_title': course.title,
            'total_enrolled': total,
            'completed': completed,
            'in_progress': enrollments.filter(status='in_progress').count(),
            'completion_rate': (completed / total * 100) if total > 0 else 0
        })

    return Response({
        'organization': org.name,
        'generated_at': timezone.now(),
        'courses': report_data
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsOrganizationAdmin])
def user_activity_report(request):
    """Get user activity report."""
    user = request.user

    if not user.organization:
        return Response({'error': 'User has no organization.'}, status=400)

    org = user.organization

    from courses.models import CourseEnrollment
    from quizzes.models import QuizAttempt
    from gamification.models import UserProgress

    users = org.users.filter(is_active=True)

    report_data = []

    for u in users:
        enrollments = CourseEnrollment.objects.filter(user=u)
        completed_courses = enrollments.filter(status='completed').count()

        quizzes = QuizAttempt.objects.filter(user=u, completed_at__isnull=False)
        passed_quizzes = quizzes.filter(passed=True).count()

        try:
            progress = UserProgress.objects.get(user=u)
            points = progress.total_points
            level = progress.level
        except UserProgress.DoesNotExist:
            points = 0
            level = 1

        report_data.append({
            'user_id': u.id,
            'email': u.email,
            'name': u.get_full_name(),
            'department': u.department,
            'completed_courses': completed_courses,
            'passed_quizzes': passed_quizzes,
            'total_points': points,
            'level': level,
            'last_login': u.last_login_at
        })

    return Response({
        'organization': org.name,
        'generated_at': timezone.now(),
        'users': report_data
    })
