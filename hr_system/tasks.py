"""
Celery tasks for HR System email notifications
"""
from celery import shared_task
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils import timezone
from django.conf import settings
from datetime import timedelta
from .models import (
    JobApplication, Interview, Offer, Job, EmployerProfile,
    RecruiterProfile, CandidateProfile, JobAnalytics, RecruiterAnalytics
)


@shared_task
def send_application_notification_email(application_id, notification_type):
    """
    Send email notification for job application events
    """
    try:
        application = JobApplication.objects.select_related(
            'job', 'candidate', 'employer', 'recruiter'
        ).get(id=application_id)

        # Email templates based on notification type
        email_templates = {
            'new_application': {
                'subject': f'New Application Received - {application.job.title}',
                'template': 'emails/new_application.html',
                'recipients': [application.employer.user.email] if application.employer else [],
            },
            'application_reviewed': {
                'subject': f'Application Reviewed - {application.job.title}',
                'template': 'emails/application_reviewed.html',
                'recipients': [application.candidate.email],
            },
            'interview_scheduled': {
                'subject': f'Interview Scheduled - {application.job.title}',
                'template': 'emails/interview_scheduled.html',
                'recipients': [application.candidate.email],
            },
            'offer_received': {
                'subject': f'Job Offer Received - {application.job.title}',
                'template': 'emails/offer_received.html',
                'recipients': [application.candidate.email],
            },
        }

        if notification_type in email_templates:
            template_config = email_templates[notification_type]

            # Prepare context for email template
            context = {
                'application': application,
                'candidate': application.candidate,
                'job': application.job,
                'company': application.job.company,
                'employer': application.employer,
                'site_name': 'HR Management System',
            }

            # Add additional context based on notification type
            if notification_type == 'interview_scheduled':
                context['interview'] = Interview.objects.filter(
                    job_application=application
                ).order_by('-created_at').first()

            elif notification_type == 'offer_received':
                context['offer'] = Offer.objects.filter(
                    job_application=application
                ).order_by('-created_at').first()

            # Render email content
            html_content = render_to_string(template_config['template'], context)
            text_content = f"""
            Hello,

            {context.get('message', 'You have a new notification regarding your job application.')}

            Job: {application.job.title}
            Company: {application.job.company.name}

            Please log in to your dashboard for more details.

            Best regards,
            HR Management System
            """

            # Send email
            send_mail(
                subject=template_config['subject'],
                message=text_content,
                html_message=html_content,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=template_config['recipients'],
                fail_silently=False,
            )

            return f"Email sent successfully for {notification_type}"

    except Exception as e:
        return f"Failed to send email: {str(e)}"


@shared_task
def send_daily_application_reminders():
    """
    Send daily reminders to employers about pending applications
    """
    try:
        # Get employers with pending applications (not reviewed in last 3 days)
        three_days_ago = timezone.now() - timedelta(days=3)

        employers_with_pending = EmployerProfile.objects.filter(
            job_applications__status='applied',
            job_applications__applied_date__lt=three_days_ago
        ).distinct()

        emails_sent = 0

        for employer in employers_with_pending:
            pending_count = JobApplication.objects.filter(
                employer=employer,
                status='applied',
                applied_date__lt=three_days_ago
            ).count()

            if pending_count > 0:
                context = {
                    'employer': employer,
                    'pending_count': pending_count,
                    'pending_applications': JobApplication.objects.filter(
                        employer=employer,
                        status='applied',
                        applied_date__lt=three_days_ago
                    )[:5],  # Show first 5
                    'site_name': 'HR Management System',
                }

                html_content = render_to_string('emails/daily_reminder.html', context)

                send_mail(
                    subject=f'[HR System] {pending_count} Pending Applications Need Review',
                    message=f'You have {pending_count} pending job applications that need review.',
                    html_message=html_content,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[employer.user.email],
                    fail_silently=False,
                )

                emails_sent += 1

        return f"Sent {emails_sent} daily reminder emails"

    except Exception as e:
        return f"Failed to send daily reminders: {str(e)}"


@shared_task
def send_weekly_recruiter_reports():
    """
    Send weekly performance reports to recruiters
    """
    try:
        # Get all recruiters
        recruiters = RecruiterProfile.objects.select_related('user', 'analytics')

        emails_sent = 0

        for recruiter in recruiters:
            # Calculate weekly stats
            week_ago = timezone.now() - timedelta(days=7)

            weekly_stats = {
                'applications_reviewed': JobApplication.objects.filter(
                    recruiter=recruiter,
                    status_updated_date__gte=week_ago
                ).exclude(status='applied').count(),

                'interviews_scheduled': Interview.objects.filter(
                    job_application__recruiter=recruiter,
                    created_at__gte=week_ago
                ).count(),

                'offers_made': Offer.objects.filter(
                    job_application__recruiter=recruiter,
                    created_at__gte=week_ago
                ).count(),

                'offers_accepted': Offer.objects.filter(
                    job_application__recruiter=recruiter,
                    status='accepted',
                    updated_at__gte=week_ago
                ).count(),
            }

            context = {
                'recruiter': recruiter,
                'weekly_stats': weekly_stats,
                'site_name': 'HR Management System',
            }

            html_content = render_to_string('emails/weekly_report.html', context)

            send_mail(
                subject='[HR System] Your Weekly Recruitment Report',
                message='Your weekly recruitment performance report is attached.',
                html_message=html_content,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[recruiter.user.email],
                fail_silently=False,
            )

            emails_sent += 1

        return f"Sent {emails_sent} weekly reports"

    except Exception as e:
        return f"Failed to send weekly reports: {str(e)}"


@shared_task
def send_interview_reminders():
    """
    Send reminders for upcoming interviews (24 hours before)
    """
    try:
        # Get interviews scheduled in next 24 hours
        tomorrow = timezone.now() + timedelta(days=1)
        upcoming_interviews = Interview.objects.filter(
            interview_date__lte=tomorrow,
            interview_date__gt=timezone.now()
        ).select_related('job_application__candidate', 'job_application__job')

        emails_sent = 0

        for interview in upcoming_interviews:
            context = {
                'interview': interview,
                'candidate': interview.job_application.candidate,
                'job': interview.job_application.job,
                'company': interview.job_application.job.company,
                'site_name': 'HR Management System',
            }

            html_content = render_to_string('emails/interview_reminder.html', context)

            send_mail(
                subject=f'[HR System] Interview Reminder - {interview.job_application.job.title}',
                message=f'Reminder: You have an interview scheduled for {interview.job_application.job.title}',
                html_message=html_content,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[interview.job_application.candidate.email],
                fail_silently=False,
            )

            emails_sent += 1

        return f"Sent {emails_sent} interview reminders"

    except Exception as e:
        return f"Failed to send interview reminders: {str(e)}"


@shared_task
def cleanup_old_notifications():
    """
    Clean up old notification data and temporary files
    """
    try:
        # This is a placeholder for cleanup tasks
        # In a real implementation, you might:
        # - Delete old notification logs
        # - Clean up temporary uploaded files
        # - Archive old application data
        # - Remove expired sessions

        return "Cleanup completed successfully"

    except Exception as e:
        return f"Cleanup failed: {str(e)}"


@shared_task
def send_welcome_email(user_id):
    """
    Send welcome email to new users
    """
    try:
        from django.contrib.auth import get_user_model
        User = get_user_model()
        user = User.objects.get(id=user_id)

        context = {
            'user': user,
            'site_name': 'HR Management System',
        }

        html_content = render_to_string('emails/welcome.html', context)

        send_mail(
            subject='Welcome to HR Management System',
            message='Welcome! Your account has been created successfully.',
            html_message=html_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )

        return f"Welcome email sent to {user.email}"

    except Exception as e:
        return f"Failed to send welcome email: {str(e)}"


@shared_task
def send_password_reset_email(user_email, reset_link):
    """
    Send password reset email
    """
    try:
        context = {
            'reset_link': reset_link,
            'site_name': 'HR Management System',
        }

        html_content = render_to_string('emails/password_reset.html', context)

        send_mail(
            subject='[HR System] Password Reset Request',
            message=f'Click here to reset your password: {reset_link}',
            html_message=html_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user_email],
            fail_silently=False,
        )

        return f"Password reset email sent to {user_email}"

    except Exception as e:
        return f"Failed to send password reset email: {str(e)}"
