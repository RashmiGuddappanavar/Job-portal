"""
Signal handlers for HR System with real-time notifications
"""

import asyncio
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.utils import timezone
from .models import (
    JobApplication,
    Job,
    JobAnalytics,
    RecruiterAnalytics,
    CandidateAnalytics,
    CandidateProfile,
    RecruiterProfile,
    Interview,
    Offer,
    Message,
)
from .consumers import (
    send_employer_notification,
    send_recruiter_notification,
    send_candidate_notification,
    send_system_notification,
)
from .tasks import send_application_notification_email


@receiver(post_save, sender=JobApplication)
def update_job_analytics_on_application(sender, instance, created, **kwargs):
    """Update job analytics when application is created or updated"""
    if created:
        job = instance.job
        job.applications_count += 1
        job.save(update_fields=["applications_count"])

    try:
        analytics = JobAnalytics.objects.get(job=instance.job)
        analytics.total_applications = instance.job.applications.count()
        analytics.save()
    except JobAnalytics.DoesNotExist:
        JobAnalytics.objects.create(job=instance.job)


@receiver(post_save, sender=Job)
def create_job_analytics(sender, instance, created, **kwargs):
    """Create job analytics when job is created"""
    if created:
        JobAnalytics.objects.get_or_create(job=instance)


@receiver(post_save, sender=RecruiterProfile)
def create_recruiter_analytics(sender, instance, created, **kwargs):
    """Create recruiter analytics when profile is created"""
    if created:
        RecruiterAnalytics.objects.get_or_create(recruiter=instance)


@receiver(post_save, sender=CandidateProfile)
def create_candidate_analytics(sender, instance, created, **kwargs):
    """Create candidate analytics when profile is created"""
    if created:
        CandidateAnalytics.objects.get_or_create(candidate=instance)


@receiver(post_save, sender=CandidateProfile)
def update_candidate_analytics(sender, instance, **kwargs):
    """Update candidate analytics"""
    try:
        analytics = CandidateAnalytics.objects.get(candidate=instance)
        analytics.total_applications = instance.get_applications_count()
        analytics.profile_completion_percentage = instance.profile_completion
        analytics.save()
    except CandidateAnalytics.DoesNotExist:
        CandidateAnalytics.objects.create(candidate=instance)


# ============================================================================
# REAL-TIME NOTIFICATION SIGNALS
# ============================================================================


@receiver(post_save, sender=JobApplication)
def notify_new_application(sender, instance, created, **kwargs):
    """Send real-time notification when new application is submitted"""
    if created:
        # Send email notification
        send_application_notification_email.delay(instance.id, "new_application")

        # Notify employer
        if hasattr(instance.job, "employer") and instance.job.employer:
            employer_id = instance.job.employer.id
            notification_data = {
                "type": "new_application",
                "title": "New Application Received",
                "message": f"{instance.candidate.get_full_name()} applied for {instance.job.title}",
                "job_id": instance.job.id,
                "application_id": instance.id,
                "timestamp": str(timezone.now()),
                "sound": "notification.mp3",
            }

            # Send notification asynchronously
            asyncio.create_task(send_employer_notification(employer_id, notification_data))

        # Notify assigned recruiter
        if hasattr(instance.job, "recruiter") and instance.job.recruiter:
            recruiter_id = instance.job.recruiter.id
            notification_data = {
                "type": "new_application",
                "title": "New Application Assigned",
                "message": f"{instance.candidate.get_full_name()} applied for {instance.job.title}",
                "job_id": instance.job.id,
                "application_id": instance.id,
                "timestamp": str(timezone.now()),
                "sound": "notification.mp3",
            }

            asyncio.create_task(send_recruiter_notification(recruiter_id, notification_data))


@receiver(post_save, sender=Interview)
def notify_interview_scheduled(sender, instance, created, **kwargs):
    """Send real-time notification when interview is scheduled"""
    if created:
        candidate_id = instance.job_application.candidate.id
        notification_data = {
            "type": "interview_scheduled",
            "title": "Interview Scheduled",
            "message": f'Interview scheduled for {instance.job_application.job.title} on {instance.interview_date.strftime("%B %d, %Y at %H:%M")}',
            "interview_id": instance.id,
            "job_id": instance.job_application.job.id,
            "timestamp": str(timezone.now()),
            "sound": "interview.mp3",
        }

        asyncio.create_task(send_candidate_notification(candidate_id, notification_data))


@receiver(post_save, sender=Offer)
def notify_offer_sent(sender, instance, created, **kwargs):
    """Send real-time notification when offer is sent"""
    if created:
        candidate_id = instance.job_application.candidate.id
        notification_data = {
            "type": "offer_received",
            "title": "Job Offer Received",
            "message": f"You received an offer for {instance.job_application.job.title}",
            "offer_id": instance.id,
            "job_id": instance.job_application.job.id,
            "timestamp": str(timezone.now()),
            "sound": "offer.mp3",
        }

        asyncio.create_task(send_candidate_notification(candidate_id, notification_data))


@receiver(post_save, sender=Message)
def notify_new_message(sender, instance, created, **kwargs):
    """Send real-time notification when new message is sent"""
    if created:
        recipient_id = instance.recipient.id
        notification_data = {
            "type": "new_message",
            "title": "New Message",
            "message": f"Message from {instance.sender.get_full_name()}: {instance.subject}",
            "message_id": instance.id,
            "sender_id": instance.sender.id,
            "timestamp": str(timezone.now()),
            "sound": "message.mp3",
        }

        asyncio.create_task(send_candidate_notification(recipient_id, notification_data))


@receiver(post_save, sender=Job)
def notify_job_posted(sender, instance, created, **kwargs):
    """Send real-time notification when new job is posted"""
    if created:
        # Send system-wide notification for new job postings
        notification_data = {
            "type": "new_job",
            "title": "New Job Posted",
            "message": f"{instance.title} at {instance.company.name}",
            "job_id": instance.id,
            "company_id": instance.company.id,
            "timestamp": str(timezone.now()),
            "sound": "job.mp3",
        }

        asyncio.create_task(send_system_notification(notification_data))


@receiver(post_save, sender=JobApplication)
def notify_application_status_change(sender, instance, created, **kwargs):
    """Send real-time notification when application status changes"""
    if not created and instance.status != instance._original_status:
        candidate_id = instance.candidate.id
        status_messages = {
            "reviewed": "Your application has been reviewed",
            "shortlisted": "Congratulations! You have been shortlisted",
            "selected": "Great news! You have been selected for the next round",
            "rejected": "Your application status has been updated",
            "offer_sent": "You have received a job offer",
            "accepted": "Congratulations! Your offer has been accepted",
            "rejected_offer": "The job offer status has been updated",
            "joined": "Welcome! You have joined the team",
        }

        message = status_messages.get(instance.status, f"Application status updated to {instance.status}")

        notification_data = {
            "type": "status_update",
            "title": "Application Status Update",
            "message": f"{message} for {instance.job.title}",
            "application_id": instance.id,
            "job_id": instance.job.id,
            "status": instance.status,
            "timestamp": str(timezone.now()),
            "sound": "status.mp3",
        }

        asyncio.create_task(send_candidate_notification(candidate_id, notification_data))
