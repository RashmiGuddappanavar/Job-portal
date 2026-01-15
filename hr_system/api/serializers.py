"""
REST Framework serializers for HR System
"""

from rest_framework import serializers
from ..models import (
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
)


class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = [
            "id",
            "name",
            "description",
            "logo",
            "website",
            "industry",
            "company_size",
            "location",
            "is_verified",
            "is_active",
        ]


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ["id", "name", "category", "description", "icon", "popularity"]


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = [
            "id",
            "user",
            "role",
            "company",
            "profile_image",
            "bio",
            "phone",
            "location",
            "years_experience",
            "is_verified",
        ]


class EmployerProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmployerProfile
        fields = ["id", "user", "company", "department", "designation", "can_post_jobs", "is_approved"]


class RecruiterProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = RecruiterProfile
        fields = ["id", "user", "company", "specialization", "assigned_positions", "performance_score", "is_active"]


class CandidateProfileSerializer(serializers.ModelSerializer):
    skills = SkillSerializer(many=True, read_only=True)

    class Meta:
        model = CandidateProfile
        fields = [
            "id",
            "user",
            "headline",
            "summary",
            "location",
            "current_company",
            "current_title",
            "years_experience",
            "skills",
            "certifications",
            "portfolio_url",
            "phone",
            "is_open_to_work",
            "profile_completion",
        ]


class JobSerializer(serializers.ModelSerializer):
    skills_required = SkillSerializer(many=True, read_only=True)
    company_name = serializers.CharField(source="company.name", read_only=True)

    class Meta:
        model = Job
        fields = [
            "id",
            "title",
            "description",
            "requirements",
            "responsibilities",
            "location",
            "location_type",
            "job_type",
            "experience_level",
            "salary_min",
            "salary_max",
            "currency",
            "company",
            "company_name",
            "industry",
            "department",
            "skills_required",
            "benefits",
            "vacancy_count",
            "status",
            "is_featured",
            "posted_date",
            "close_date",
            "applications_count",
            "views_count",
        ]


class JobApplicationSerializer(serializers.ModelSerializer):
    job_title = serializers.CharField(source="job.title", read_only=True)
    candidate_name = serializers.CharField(source="candidate.get_full_name", read_only=True)

    class Meta:
        model = JobApplication
        fields = [
            "id",
            "job",
            "job_title",
            "candidate",
            "candidate_name",
            "employer",
            "recruiter",
            "resume",
            "cover_letter",
            "status",
            "rating",
            "notes",
            "applied_date",
            "status_updated_date",
        ]


class MessageSerializer(serializers.ModelSerializer):
    sender_email = serializers.CharField(source="sender.email", read_only=True)
    recipient_email = serializers.CharField(source="recipient.email", read_only=True)

    class Meta:
        model = Message
        fields = [
            "id",
            "sender",
            "sender_email",
            "recipient",
            "recipient_email",
            "subject",
            "body",
            "is_read",
            "created_at",
            "read_at",
        ]


class InterviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Interview
        fields = [
            "id",
            "job_application",
            "interviewer",
            "interview_date",
            "interview_type",
            "description",
            "notes",
            "status",
            "feedback",
            "rating",
            "created_at",
            "updated_at",
        ]


class OfferSerializer(serializers.ModelSerializer):
    class Meta:
        model = Offer
        fields = [
            "id",
            "job_application",
            "position",
            "salary",
            "currency",
            "start_date",
            "benefits",
            "offer_validity",
            "status",
            "offer_document",
            "created_at",
            "updated_at",
        ]
