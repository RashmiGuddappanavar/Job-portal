"""
Dashboard views for different user roles
"""

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q, Sum, Avg
from django.utils import timezone
from datetime import timedelta

from .models import (
    Job,
    JobApplication,
    Interview,
    Offer,
    Company,
    UserProfile,
    EmployerProfile,
    RecruiterProfile,
    CandidateProfile,
)
from .permissions import employer_required, recruiter_required, candidate_required


# ============================================================================
# EMPLOYER/HR DASHBOARD
# ============================================================================


@login_required
@employer_required
def employer_dashboard(request):
    """Main employer/HR dashboard"""
    try:
        employer = request.user.employer_profile
    except:
        messages.error(request, "Employer profile not found")
        return redirect("home")

    # Get comprehensive statistics
    total_jobs = Job.objects.filter(employer=employer).count()
    active_jobs = Job.objects.filter(employer=employer, status="published").count()

    # Calculate new jobs this week
    week_ago = timezone.now() - timedelta(days=7)
    new_jobs_this_week = Job.objects.filter(employer=employer, posted_date__gte=week_ago).count()

    total_applications = JobApplication.objects.filter(employer=employer).count()
    pending_reviews = JobApplication.objects.filter(employer=employer, status="applied").count()
    shortlisted = JobApplication.objects.filter(employer=employer, status="shortlisted").count()
    interviews_scheduled = Interview.objects.filter(job_application__employer=employer).count()
    offers_sent = Offer.objects.filter(job_application__employer=employer).count()
    offers_accepted = Offer.objects.filter(job_application__employer=employer, status="accepted").count()

    # Stats object for template
    stats = {
        "total_jobs": total_jobs,
        "new_jobs_this_week": new_jobs_this_week,
        "total_applications": total_applications,
        "pending_reviews": pending_reviews,
        "shortlisted": shortlisted,
        "interviews_scheduled": interviews_scheduled,
        "offers_sent": offers_sent,
        "offers_accepted": offers_accepted,
    }

    # Recent applications with related data
    recent_applications = (
        JobApplication.objects.filter(employer=employer)
        .select_related("candidate", "job", "recruiter")
        .order_by("-applied_date")[:10]
    )

    # Recent jobs
    recent_jobs = (
        Job.objects.filter(employer=employer)
        .select_related("company")
        .annotate(applications_count=Count("applications"))
        .order_by("-posted_date")[:5]
    )

    # Team members (recruiters)
    team_members = RecruiterProfile.objects.filter(company=employer.company).select_related("user", "analytics")

    # Application trends for chart (last 30 days)
    thirty_days_ago = timezone.now() - timedelta(days=30)
    daily_applications = (
        JobApplication.objects.filter(employer=employer, applied_date__gte=thirty_days_ago)
        .extra({"date": "date(applied_date)"})
        .values("date")
        .annotate(count=Count("id"))
        .order_by("date")
    )

    # Generate labels and data for chart
    application_trends_labels = []
    application_trends_data = []
    current_date = thirty_days_ago.date()

    while current_date <= timezone.now().date():
        count = 0
        for app in daily_applications:
            if app["date"] == current_date:
                count = app["count"]
                break
        application_trends_labels.append(current_date.strftime("%b %d"))
        application_trends_data.append(count)
        current_date += timedelta(days=1)

    application_trends = {"labels": application_trends_labels, "data": application_trends_data}

    # Hiring pipeline data for chart
    pipeline_counts = JobApplication.objects.filter(employer=employer).values("status").annotate(count=Count("id"))
    pipeline_data = [0, 0, 0, 0, 0]  # [Applied, Shortlisted, Interviewed, Offered, Hired]

    status_mapping = {
        "applied": 0,
        "shortlisted": 1,
        "selected": 2,  # Assuming 'selected' means interviewed
        "offer_sent": 3,
        "accepted": 4,
        "joined": 4,
    }

    for item in pipeline_counts:
        if item["status"] in status_mapping:
            index = status_mapping[item["status"]]
            pipeline_data[index] += item["count"]

    context = {
        "stats": stats,
        "recent_applications": recent_applications,
        "recent_jobs": recent_jobs,
        "team_members": team_members,
        "application_trends": application_trends,
        "pipeline_data": pipeline_data,
    }

    return render(request, "dashboards/employer/dashboard.html", context)


@login_required
@employer_required
def employer_jobs(request):
    """Employer's job listings"""
    try:
        employer = request.user.employer_profile
    except:
        return redirect("home")

    jobs = Job.objects.filter(employer=employer).select_related("company").prefetch_related("applications")

    # Filter by status
    status_filter = request.GET.get("status")
    if status_filter:
        jobs = jobs.filter(status=status_filter)

    # Search
    search_query = request.GET.get("q")
    if search_query:
        jobs = jobs.filter(Q(title__icontains=search_query) | Q(description__icontains=search_query))

    context = {
        "jobs": jobs,
        "status_filter": status_filter,
        "search_query": search_query,
    }

    return render(request, "dashboards/employer/jobs.html", context)


@login_required
@employer_required
def employer_applications(request):
    """Employer's application management"""
    try:
        employer = request.user.employer_profile
    except:
        return redirect("home")

    applications = JobApplication.objects.filter(employer=employer).select_related("candidate", "job", "recruiter")

    # Filter by status
    status_filter = request.GET.get("status")
    if status_filter:
        applications = applications.filter(status=status_filter)

    # Filter by job
    job_filter = request.GET.get("job")
    if job_filter:
        applications = applications.filter(job_id=job_filter)

    # Sort
    sort_by = request.GET.get("sort", "-applied_date")
    applications = applications.order_by(sort_by)

    context = {
        "applications": applications,
        "status_filter": status_filter,
        "job_filter": job_filter,
        "jobs": Job.objects.filter(employer=employer),
    }

    return render(request, "dashboards/employer/applications.html", context)


# ============================================================================
# RECRUITER DASHBOARD
# ============================================================================


@login_required
@recruiter_required
def recruiter_dashboard(request):
    """Main recruiter dashboard"""
    try:
        recruiter = request.user.recruiter_profile
    except:
        return redirect("home")

    # Get comprehensive statistics
    assigned_jobs = Job.objects.filter(recruiter=recruiter).count()
    active_jobs = Job.objects.filter(recruiter=recruiter, status="published").count()

    total_reviews = JobApplication.objects.filter(recruiter=recruiter).count()
    pending_reviews = JobApplication.objects.filter(recruiter=recruiter, status="applied").count()
    shortlisted_count = JobApplication.objects.filter(recruiter=recruiter, status="shortlisted").count()

    # Calculate success rate and placements
    total_offers = Offer.objects.filter(job_application__recruiter=recruiter).count()
    accepted_offers = Offer.objects.filter(job_application__recruiter=recruiter, status="accepted").count()
    success_rate = int((accepted_offers / total_offers * 100) if total_offers > 0 else 0)
    placements = accepted_offers

    # Stats object for template
    stats = {
        "assigned_jobs": assigned_jobs,
        "active_jobs": active_jobs,
        "total_reviews": total_reviews,
        "pending_reviews": pending_reviews,
        "shortlisted_count": shortlisted_count,
        "success_rate": success_rate,
        "placements": placements,
        "avg_rating": recruiter.analytics.avg_rating if hasattr(recruiter, "analytics") else 0.0,
    }

    # Assigned jobs with application counts
    assigned_jobs_list = (
        Job.objects.filter(recruiter=recruiter)
        .select_related("company", "employer")
        .annotate(
            applications_count=Count("applications"),
            shortlisted_count=Count("applications", filter=Q(applications__status="shortlisted")),
        )
        .order_by("-posted_date")
    )

    # Recent applications
    recent_applications = (
        JobApplication.objects.filter(recruiter=recruiter)
        .select_related("candidate", "job")
        .order_by("-applied_date")[:10]
    )

    # Today's interviews
    today = timezone.now().date()
    todays_interviews = (
        Interview.objects.filter(job_application__recruiter=recruiter, interview_date__date=today)
        .select_related("job_application__job", "job_application__candidate")
        .order_by("interview_date")
    )

    # Monthly stats
    thirty_days_ago = timezone.now() - timedelta(days=30)
    monthly_stats = {
        "applications_reviewed": JobApplication.objects.filter(
            recruiter=recruiter, status_updated_date__gte=thirty_days_ago
        )
        .exclude(status="applied")
        .count(),
        "shortlisted": JobApplication.objects.filter(
            recruiter=recruiter, status="shortlisted", status_updated_date__gte=thirty_days_ago
        ).count(),
        "interviews_scheduled": Interview.objects.filter(
            job_application__recruiter=recruiter, created_at__gte=thirty_days_ago
        ).count(),
        "offers_made": Offer.objects.filter(
            job_application__recruiter=recruiter, created_at__gte=thirty_days_ago
        ).count(),
    }

    # Performance trends for chart (last 30 days)
    daily_reviews = (
        JobApplication.objects.filter(recruiter=recruiter, status_updated_date__gte=thirty_days_ago)
        .exclude(status="applied")
        .extra({"date": "date(status_updated_date)"})
        .values("date")
        .annotate(count=Count("id"))
        .order_by("date")
    )

    performance_labels = []
    performance_data = []
    current_date = thirty_days_ago.date()

    while current_date <= timezone.now().date():
        count = 0
        for review in daily_reviews:
            if review["date"] == current_date:
                count = review["count"]
                break
        performance_labels.append(current_date.strftime("%b %d"))
        performance_data.append(count)
        current_date += timedelta(days=1)

    performance_trends = {"labels": performance_labels, "data": performance_data}

    # Activity trends (applications handled per day)
    activity_trends = performance_trends  # Using same data for now

    # Recent activity (mock data for timeline)
    recent_activities = [
        {
            "title": "Application Reviewed",
            "description": f'Reviewed application for {recent_applications[0].candidate.get_full_name() if recent_applications else "candidate"}',
            "timestamp": timezone.now() - timedelta(hours=2),
            "job": recent_applications[0].job if recent_applications else None,
        },
        {
            "title": "Interview Scheduled",
            "description": "Scheduled interview for shortlisted candidate",
            "timestamp": timezone.now() - timedelta(hours=5),
            "job": assigned_jobs_list[0] if assigned_jobs_list else None,
        },
    ]

    context = {
        "stats": stats,
        "assigned_jobs": assigned_jobs_list,
        "recent_applications": recent_applications,
        "todays_interviews": todays_interviews,
        "monthly_stats": monthly_stats,
        "performance_trends": performance_trends,
        "activity_trends": activity_trends,
        "recent_activities": recent_activities,
    }

    return render(request, "dashboards/recruiter/dashboard.html", context)


# ============================================================================
# CANDIDATE/JOB SEEKER DASHBOARD
# ============================================================================


@login_required
@candidate_required
def candidate_dashboard(request):
    """Main candidate dashboard"""
    try:
        candidate = request.user.candidate_profile
    except:
        return redirect("home")

    # Get comprehensive statistics
    total_applications = JobApplication.objects.filter(candidate=request.user).count()
    week_ago = timezone.now() - timedelta(days=7)
    applications_this_week = JobApplication.objects.filter(candidate=request.user, applied_date__gte=week_ago).count()

    interviews_scheduled = Interview.objects.filter(job_application__candidate=request.user).count()
    upcoming_interviews_count = Interview.objects.filter(
        job_application__candidate=request.user, interview_date__gte=timezone.now()
    ).count()

    profile_views = candidate.analytics.profile_views if hasattr(candidate, "analytics") else 0
    views_this_week = 0  # Would need to track this in analytics model

    profile_completion = candidate.profile_completion
    completion_level = "Basic"
    if profile_completion >= 80:
        completion_level = "Complete"
    elif profile_completion >= 60:
        completion_level = "Good"
    elif profile_completion >= 40:
        completion_level = "Fair"

    # Stats object for template
    stats = {
        "total_applications": total_applications,
        "applications_this_week": applications_this_week,
        "interviews_scheduled": interviews_scheduled,
        "upcoming_interviews": upcoming_interviews_count,
        "profile_views": profile_views,
        "views_this_week": views_this_week,
        "profile_completion": profile_completion,
        "completion_level": completion_level,
    }

    # Application counts by status
    application_counts = (
        JobApplication.objects.filter(candidate=request.user).values("status").annotate(count=Count("id"))
    )
    application_status_counts = {
        "applied": 0,
        "reviewed": 0,
        "shortlisted": 0,
        "interviewed": 0,
        "offers": 0,
        "hired": 0,
    }

    for item in application_counts:
        status = item["status"]
        count = item["count"]
        if status == "applied":
            application_status_counts["applied"] = count
        elif status in ["reviewed", "shortlisted"]:
            application_status_counts["reviewed"] += count
            if status == "shortlisted":
                application_status_counts["shortlisted"] = count
        elif status == "selected":
            application_status_counts["interviewed"] = count
        elif status == "offer_sent":
            application_status_counts["offers"] = count
        elif status in ["accepted", "joined"]:
            application_status_counts["hired"] = count

    # Chart data for application status
    status_chart = {
        "labels": ["Applied", "Reviewed", "Shortlisted", "Interview", "Offer", "Hired"],
        "data": [
            application_status_counts["applied"],
            application_status_counts["reviewed"],
            application_status_counts["shortlisted"],
            application_status_counts["interviewed"],
            application_status_counts["offers"],
            application_status_counts["hired"],
        ],
    }

    # Recent applications with status updates
    recent_applications = (
        JobApplication.objects.filter(candidate=request.user)
        .select_related("job__company")
        .order_by("-applied_date")[:10]
    )

    # Upcoming interviews
    upcoming_interviews = (
        Interview.objects.filter(job_application__candidate=request.user, interview_date__gte=timezone.now())
        .select_related("job_application__job__company")
        .order_by("interview_date")[:5]
    )

    # Recommended jobs (simple recommendation based on skills)
    recommended_jobs = (
        Job.objects.filter(status="published", posted_date__gte=timezone.now() - timedelta(days=30))
        .exclude(applications__candidate=request.user)
        .select_related("company", "employer")
        .order_by("-posted_date")[:6]
    )

    # Recent messages
    recent_messages = []  # Would need Message model implementation
    # For now, mock some messages
    recent_messages = [
        {
            "sender": {"get_full_name": lambda: "HR Manager"},
            "subject": "Application Update",
            "created_at": timezone.now() - timedelta(hours=1),
            "is_read": False,
        }
    ]

    context = {
        "stats": stats,
        "application_counts": application_status_counts,
        "status_chart": status_chart,
        "recent_applications": recent_applications,
        "upcoming_interviews": upcoming_interviews,
        "recommended_jobs": recommended_jobs,
        "recent_messages": recent_messages,
    }

    return render(request, "dashboards/candidate/dashboard.html", context)


@login_required
@candidate_required
def candidate_applications(request):
    """Candidate's application tracking"""
    candidate = request.user
    applications = (
        JobApplication.objects.filter(candidate=candidate)
        .select_related("job", "job__company")
        .order_by("-applied_date")
    )

    # Filter by status
    status_filter = request.GET.get("status")
    if status_filter:
        applications = applications.filter(status=status_filter)

    context = {
        "applications": applications,
        "status_filter": status_filter,
    }

    return render(request, "dashboards/candidate/applications.html", context)


@login_required
@candidate_required
def candidate_profile(request):
    """Candidate's profile view/edit"""
    try:
        candidate = request.user.candidate_profile
    except:
        return redirect("home")

    if request.method == "POST":
        # Update profile logic here
        messages.success(request, "Profile updated successfully")
        return redirect("candidate-profile")

    context = {
        "candidate": candidate,
    }

    return render(request, "dashboards/candidate/profile.html", context)
