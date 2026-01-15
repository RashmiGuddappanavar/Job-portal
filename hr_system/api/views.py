"""
REST API views for HR System
"""

from rest_framework import viewsets, status, generics
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.utils import timezone
from django.db.models import Count, Q, Sum, Avg
from datetime import timedelta
from .serializers import (
    CompanySerializer,
    SkillSerializer,
    UserProfileSerializer,
    EmployerProfileSerializer,
    RecruiterProfileSerializer,
    CandidateProfileSerializer,
    JobSerializer,
    JobApplicationSerializer,
    MessageSerializer,
    InterviewSerializer,
    OfferSerializer,
)
from hr_system.models import (
    Company,
    Skill,
    UserProfile,
    EmployerProfile,
    RecruiterProfile,
    CandidateProfile,
    Job,
    JobApplication,
    Message,
    Interview,
    Offer,
    JobAnalytics,
    RecruiterAnalytics,
    CandidateAnalytics,
)
from hr_system.permissions import employer_required, recruiter_required, candidate_required


# ============================================================================
# AUTHENTICATION VIEWS
# ============================================================================


@api_view(["POST"])
@permission_classes([AllowAny])
def login_view(request):
    """API login endpoint"""
    username = request.data.get("username")
    password = request.data.get("password")

    if not username or not password:
        return Response({"error": "Username and password are required"}, status=status.HTTP_400_BAD_REQUEST)

    user = authenticate(username=username, password=password)

    if user:
        refresh = RefreshToken.for_user(user)
        return Response(
            {
                "refresh": str(refresh),
                "access": str(refresh.access_token),
                "user": UserProfileSerializer(user.userprofile).data,
            }
        )

    return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout_view(request):
    """API logout endpoint"""
    try:
        refresh_token = request.data.get("refresh_token")
        if refresh_token:
            token = RefreshToken(refresh_token)
            token.blacklist()
        return Response({"message": "Successfully logged out"})
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


# ============================================================================
# CORE API VIEWSETS
# ============================================================================


class CompanyViewSet(viewsets.ModelViewSet):
    """Company management API"""

    queryset = Company.objects.all()
    serializer_class = CompanySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Company.objects.all()
        search = self.request.query_params.get("search", None)
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(description__icontains=search) | Q(industry__name__icontains=search)
            )
        return queryset


class SkillViewSet(viewsets.ModelViewSet):
    """Skills management API"""

    queryset = Skill.objects.all()
    serializer_class = SkillSerializer
    permission_classes = [IsAuthenticated]


class JobViewSet(viewsets.ModelViewSet):
    """Job postings API"""

    queryset = Job.objects.select_related("company", "employer", "recruiter")
    serializer_class = JobSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Job.objects.select_related("company", "employer", "recruiter")

        # Filter by employer if specified
        employer_id = self.request.query_params.get("employer", None)
        if employer_id:
            queryset = queryset.filter(employer_id=employer_id)

        # Filter by company
        company_id = self.request.query_params.get("company", None)
        if company_id:
            queryset = queryset.filter(company_id=company_id)

        # Filter by status
        job_status = self.request.query_params.get("status", None)
        if job_status:
            queryset = queryset.filter(status=job_status)

        # Search functionality
        search = self.request.query_params.get("search", None)
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | Q(description__icontains=search) | Q(company__name__icontains=search)
            )

        # Location filter
        location = self.request.query_params.get("location", None)
        if location:
            queryset = queryset.filter(location__icontains=location)

        # Job type filter
        job_type = self.request.query_params.get("job_type", None)
        if job_type:
            queryset = queryset.filter(job_type=job_type)

        return queryset.order_by("-posted_date")

    @action(detail=True, methods=["post"])
    def apply(self, request, pk=None):
        """Apply for a job"""
        job = self.get_object()
        candidate = request.user.candidate_profile

        # Check if already applied
        existing_application = JobApplication.objects.filter(job=job, candidate=request.user).exists()

        if existing_application:
            return Response({"error": "You have already applied for this job"}, status=status.HTTP_400_BAD_REQUEST)

        application_data = {
            "job": job.id,
            "candidate": candidate.id,
            "employer": job.employer.id if job.employer else None,
            "recruiter": job.recruiter.id if job.recruiter else None,
            "status": "applied",
        }

        serializer = JobApplicationSerializer(data=application_data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class JobApplicationViewSet(viewsets.ModelViewSet):
    """Job applications API"""

    queryset = JobApplication.objects.select_related("job", "candidate", "employer", "recruiter")
    serializer_class = JobApplicationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = JobApplication.objects.select_related("job", "candidate", "employer", "recruiter")

        user = self.request.user

        # Filter based on user role
        if hasattr(user, "employer_profile"):
            queryset = queryset.filter(employer=user.employer_profile)
        elif hasattr(user, "recruiter_profile"):
            queryset = queryset.filter(recruiter=user.recruiter_profile)
        elif hasattr(user, "candidate_profile"):
            queryset = queryset.filter(candidate=user)

        # Status filter
        application_status = self.request.query_params.get("status", None)
        if application_status:
            queryset = queryset.filter(status=application_status)

        # Job filter
        job_id = self.request.query_params.get("job", None)
        if job_id:
            queryset = queryset.filter(job_id=job_id)

        return queryset.order_by("-applied_date")

    @action(detail=True, methods=["post"])
    def update_status(self, request, pk=None):
        """Update application status"""
        application = self.get_object()
        new_status = request.data.get("status")

        if not new_status:
            return Response({"error": "Status is required"}, status=status.HTTP_400_BAD_REQUEST)

        # Store original status for comparison
        application._original_status = application.status
        application.status = new_status
        application.status_updated_date = timezone.now()
        application.save()

        serializer = self.get_serializer(application)
        return Response(serializer.data)


class InterviewViewSet(viewsets.ModelViewSet):
    """Interview scheduling API"""

    queryset = Interview.objects.select_related("job_application")
    serializer_class = InterviewSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Interview.objects.select_related("job_application")

        user = self.request.user

        # Filter based on user role
        if hasattr(user, "employer_profile"):
            queryset = queryset.filter(job_application__employer=user.employer_profile)
        elif hasattr(user, "recruiter_profile"):
            queryset = queryset.filter(job_application__recruiter=user.recruiter_profile)
        elif hasattr(user, "candidate_profile"):
            queryset = queryset.filter(job_application__candidate=user)

        # Date filter
        date_from = self.request.query_params.get("date_from", None)
        if date_from:
            queryset = queryset.filter(interview_date__gte=date_from)

        date_to = self.request.query_params.get("date_to", None)
        if date_to:
            queryset = queryset.filter(interview_date__lte=date_to)

        return queryset.order_by("interview_date")


class OfferViewSet(viewsets.ModelViewSet):
    """Job offers API"""

    queryset = Offer.objects.select_related("job_application")
    serializer_class = OfferSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Offer.objects.select_related("job_application")

        user = self.request.user

        # Filter based on user role
        if hasattr(user, "employer_profile"):
            queryset = queryset.filter(job_application__employer=user.employer_profile)
        elif hasattr(user, "recruiter_profile"):
            queryset = queryset.filter(job_application__recruiter=user.recruiter_profile)
        elif hasattr(user, "candidate_profile"):
            queryset = queryset.filter(job_application__candidate=user)

        # Status filter
        offer_status = self.request.query_params.get("status", None)
        if offer_status:
            queryset = queryset.filter(status=offer_status)

        return queryset.order_by("-created_at")


class MessageViewSet(viewsets.ModelViewSet):
    """Messaging system API"""

    queryset = Message.objects.select_related("sender", "recipient")
    serializer_class = MessageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Message.objects.select_related("sender", "recipient")

        user = self.request.user

        # Show messages sent to or from the user
        queryset = queryset.filter(Q(sender=user) | Q(recipient=user))

        # Filter by read status
        is_read = self.request.query_params.get("is_read", None)
        if is_read is not None:
            if is_read.lower() == "true":
                queryset = queryset.filter(is_read=True)
            elif is_read.lower() == "false":
                queryset = queryset.filter(is_read=False)

        return queryset.order_by("-created_at")

    def perform_create(self, serializer):
        serializer.save(sender=self.request.user)

    @action(detail=True, methods=["post"])
    def mark_read(self, request, pk=None):
        """Mark message as read"""
        message = self.get_object()

        # Only recipient can mark as read
        if message.recipient == request.user:
            message.is_read = True
            message.save()

            serializer = self.get_serializer(message)
            return Response(serializer.data)
        else:
            return Response({"error": "You can only mark your own messages as read"}, status=status.HTTP_403_FORBIDDEN)


# ============================================================================
# DASHBOARD API VIEWS
# ============================================================================


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def employer_stats(request):
    """Employer dashboard statistics"""
    try:
        employer = request.user.employer_profile
    except:
        return Response({"error": "Employer profile not found"}, status=404)

    # Calculate statistics
    total_jobs = Job.objects.filter(employer=employer).count()
    active_jobs = Job.objects.filter(employer=employer, status="published").count()
    total_applications = JobApplication.objects.filter(employer=employer).count()
    pending_reviews = JobApplication.objects.filter(employer=employer, status="applied").count()
    shortlisted = JobApplication.objects.filter(employer=employer, status="shortlisted").count()

    return Response(
        {
            "total_jobs": total_jobs,
            "active_jobs": active_jobs,
            "total_applications": total_applications,
            "pending_reviews": pending_reviews,
            "shortlisted": shortlisted,
        }
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def recruiter_stats(request):
    """Recruiter dashboard statistics"""
    try:
        recruiter = request.user.recruiter_profile
    except:
        return Response({"error": "Recruiter profile not found"}, status=404)

    assigned_jobs = Job.objects.filter(recruiter=recruiter).count()
    active_jobs = Job.objects.filter(recruiter=recruiter, status="published").count()
    total_reviews = JobApplication.objects.filter(recruiter=recruiter).count()
    pending_reviews = JobApplication.objects.filter(recruiter=recruiter, status="applied").count()
    shortlisted_count = JobApplication.objects.filter(recruiter=recruiter, status="shortlisted").count()

    return Response(
        {
            "assigned_jobs": assigned_jobs,
            "active_jobs": active_jobs,
            "total_reviews": total_reviews,
            "pending_reviews": pending_reviews,
            "shortlisted_count": shortlisted_count,
        }
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def candidate_stats(request):
    """Candidate dashboard statistics"""
    try:
        candidate = request.user.candidate_profile
    except:
        return Response({"error": "Candidate profile not found"}, status=404)

    total_applications = JobApplication.objects.filter(candidate=request.user).count()
    interviews_scheduled = Interview.objects.filter(job_application__candidate=request.user).count()
    profile_views = candidate.analytics.profile_views if hasattr(candidate, "analytics") else 0
    profile_completion = candidate.profile_completion

    return Response(
        {
            "total_applications": total_applications,
            "interviews_scheduled": interviews_scheduled,
            "profile_views": profile_views,
            "profile_completion": profile_completion,
        }
    )


# ============================================================================
# ANALYTICS API VIEWS
# ============================================================================


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def job_analytics(request, job_id):
    """Job-specific analytics"""
    try:
        job = Job.objects.get(id=job_id)
        analytics = JobAnalytics.objects.get(job=job)
    except JobAnalytics.DoesNotExist:
        return Response({"error": "Analytics not found"}, status=404)

    return Response(
        {
            "job_id": job.id,
            "job_title": job.title,
            "total_views": analytics.total_views,
            "total_applications": analytics.total_applications,
            "conversion_rate": analytics.conversion_rate,
            "average_time_to_hire": analytics.average_time_to_hire,
        }
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def recruiter_analytics(request, recruiter_id):
    """Recruiter performance analytics"""
    try:
        recruiter = RecruiterProfile.objects.get(id=recruiter_id)
        analytics = RecruiterAnalytics.objects.get(recruiter=recruiter)
    except RecruiterAnalytics.DoesNotExist:
        return Response({"error": "Analytics not found"}, status=404)

    return Response(
        {
            "recruiter_id": recruiter.id,
            "recruiter_name": recruiter.user.get_full_name(),
            "jobs_posted": analytics.jobs_posted,
            "applications_reviewed": analytics.applications_reviewed,
            "candidates_shortlisted": analytics.candidates_shortlisted,
            "offers_made": analytics.offers_made,
            "offers_accepted": analytics.offers_accepted,
            "avg_rating": analytics.avg_rating,
        }
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def candidate_analytics(request, candidate_id):
    """Candidate profile analytics"""
    try:
        candidate = CandidateProfile.objects.get(id=candidate_id)
        analytics = CandidateAnalytics.objects.get(candidate=candidate)
    except CandidateAnalytics.DoesNotExist:
        return Response({"error": "Analytics not found"}, status=404)

    return Response(
        {
            "candidate_id": candidate.id,
            "candidate_name": candidate.user.get_full_name(),
            "total_applications": analytics.total_applications,
            "profile_views": analytics.profile_views,
            "profile_completion_percentage": analytics.profile_completion_percentage,
            "last_activity": analytics.last_activity,
        }
    )


# ============================================================================
# NOTIFICATION API VIEWS
# ============================================================================


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def notifications_check(request):
    """Check for new notifications"""
    # This would typically check for unread notifications in the database
    # For now, return empty list as notifications are handled via WebSockets
    return Response({"notifications": [], "unread_count": 0})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def send_notification(request):
    """Send a notification (admin/employer only)"""
    from hr_system.consumers import send_system_notification, send_candidate_notification

    notification_type = request.data.get("type", "general")
    title = request.data.get("title", "")
    message = request.data.get("message", "")
    target_user_id = request.data.get("target_user_id", None)

    if not title or not message:
        return Response({"error": "Title and message are required"}, status=status.HTTP_400_BAD_REQUEST)

    notification_data = {
        "type": notification_type,
        "title": title,
        "message": message,
        "timestamp": str(timezone.now()),
        "sound": "notification.mp3",
    }

    try:
        if target_user_id:
            # Send to specific user
            import asyncio

            asyncio.create_task(send_candidate_notification(target_user_id, notification_data))
        else:
            # Send system-wide
            import asyncio

            asyncio.create_task(send_system_notification(notification_data))

        return Response({"message": "Notification sent successfully"})
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
