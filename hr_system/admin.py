"""
Admin configuration for HR System models
"""
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.db.models import Count
from .models import (
    Industry, Company, Skill, UserProfile, EmployerProfile, RecruiterProfile,
    CandidateProfile, Education, Experience, Job, JobApplication, Message,
    Interview, Offer, JobAnalytics, RecruiterAnalytics, CandidateAnalytics
)


@admin.register(Industry)
class IndustryAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at']
    search_fields = ['name']
    list_per_page = 50


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ['name', 'get_size_badge', 'is_verified', 'get_jobs_count', 'created_at']
    list_filter = ['company_size', 'is_verified', 'is_active', 'created_at']
    search_fields = ['name', 'email']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'logo', 'website')
        }),
        ('Company Details', {
            'fields': ('industry', 'company_size', 'location', 'founded_year')
        }),
        ('Contact', {
            'fields': ('email', 'phone')
        }),
        ('Status', {
            'fields': ('is_verified', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_size_badge(self, obj):
        colors = {
            'startup': '#3498db',
            'small': '#2ecc71',
            'medium': '#f39c12',
            'large': '#e74c3c',
            'enterprise': '#9b59b6'
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px;">{}</span>',
            colors.get(obj.company_size, '#95a5a6'),
            obj.get_company_size_display()
        )
    get_size_badge.short_description = 'Company Size'
    
    def get_jobs_count(self, obj):
        return obj.get_job_count()
    get_jobs_count.short_description = 'Active Jobs'


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'popularity']
    list_filter = ['category']
    search_fields = ['name']
    list_per_page = 50


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'company', 'is_verified', 'created_at']
    list_filter = ['role', 'is_verified', 'created_at']
    search_fields = ['user__email', 'company__name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(EmployerProfile)
class EmployerProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'company', 'designation', 'is_approved', 'get_jobs_count', 'created_at']
    list_filter = ['is_approved', 'company', 'created_at']
    search_fields = ['user__email', 'company__name']
    readonly_fields = ['created_at', 'updated_at']
    actions = ['approve_employers']
    
    def get_jobs_count(self, obj):
        return obj.get_total_jobs_posted()
    get_jobs_count.short_description = 'Jobs Posted'
    
    def approve_employers(self, request, queryset):
        updated = queryset.update(is_approved=True)
        self.message_user(request, f'{updated} employers approved.')
    approve_employers.short_description = 'Approve selected employers'


@admin.register(RecruiterProfile)
class RecruiterProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'company', 'specialization', 'is_active', 'performance_score', 'created_at']
    list_filter = ['specialization', 'is_active', 'company', 'created_at']
    search_fields = ['user__email', 'company__name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(CandidateProfile)
class CandidateProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'current_title', 'location', 'years_experience', 'is_open_to_work', 'profile_completion']
    list_filter = ['is_open_to_work', 'years_experience', 'created_at']
    search_fields = ['user__email', 'current_title', 'location']
    readonly_fields = ['created_at', 'updated_at', 'profile_completion']
    filter_horizontal = ['skills', 'education_history', 'experience_history']


@admin.register(Education)
class EducationAdmin(admin.ModelAdmin):
    list_display = ['candidate', 'school', 'degree', 'field', 'end_date']
    list_filter = ['created_at']
    search_fields = ['candidate__user__email', 'school', 'degree']


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ['candidate', 'title', 'company', 'employment_type', 'current_role', 'end_date']
    list_filter = ['employment_type', 'current_role', 'created_at']
    search_fields = ['candidate__user__email', 'company', 'title']


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ['title', 'company', 'status', 'location_type', 'job_type', 'get_applications_count', 'views_count', 'is_featured']
    list_filter = ['status', 'job_type', 'location_type', 'experience_level', 'company', 'posted_date']
    search_fields = ['title', 'company__name', 'location']
    readonly_fields = ['posted_date', 'updated_at', 'applications_count', 'views_count', 'get_applications_count']
    filter_horizontal = ['skills_required']
    fieldsets = (
        ('Job Posting', {
            'fields': ('employer', 'recruiter', 'company', 'title', 'description')
        }),
        ('Details', {
            'fields': ('requirements', 'responsibilities', 'benefits')
        }),
        ('Job Type & Level', {
            'fields': ('job_type', 'location_type', 'experience_level', 'employment_type', 'location')
        }),
        ('Compensation & Classification', {
            'fields': ('salary_min', 'salary_max', 'currency', 'industry', 'department', 'skills_required')
        }),
        ('Vacancies & Status', {
            'fields': ('vacancy_count', 'status', 'is_featured', 'featured_until')
        }),
        ('Analytics', {
            'fields': ('applications_count', 'views_count', 'get_applications_count'),
            'classes': ('collapse',)
        }),
        ('Dates', {
            'fields': ('posted_date', 'close_date', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_applications_count(self, obj):
        return obj.applications.count()
    get_applications_count.short_description = 'Total Applications'


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ['candidate', 'job', 'status', 'rating', 'applied_date']
    list_filter = ['status', 'rating', 'applied_date', 'job__company']
    search_fields = ['candidate__email', 'job__title']
    readonly_fields = ['applied_date', 'status_updated_date']
    fieldsets = (
        ('Application Info', {
            'fields': ('job', 'candidate', 'employer', 'recruiter')
        }),
        ('Documents', {
            'fields': ('resume', 'cover_letter')
        }),
        ('Status & Rating', {
            'fields': ('status', 'rating', 'notes')
        }),
        ('Dates', {
            'fields': ('applied_date', 'status_updated_date'),
            'classes': ('collapse',)
        }),
    )
    actions = ['mark_shortlisted', 'mark_rejected']
    
    def mark_shortlisted(self, request, queryset):
        updated = queryset.update(status='shortlisted')
        self.message_user(request, f'{updated} applications marked as shortlisted.')
    mark_shortlisted.short_description = 'Mark as shortlisted'
    
    def mark_rejected(self, request, queryset):
        updated = queryset.update(status='rejected')
        self.message_user(request, f'{updated} applications marked as rejected.')
    mark_rejected.short_description = 'Mark as rejected'


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['sender', 'recipient', 'subject', 'is_read', 'created_at']
    list_filter = ['is_read', 'created_at']
    search_fields = ['sender__email', 'recipient__email', 'subject']
    readonly_fields = ['created_at', 'read_at']


@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = ['job_application', 'interview_date', 'interview_type', 'status', 'rating']
    list_filter = ['status', 'interview_type', 'interview_date']
    search_fields = ['job_application__candidate__email', 'job_application__job__title']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    list_display = ['job_application', 'position', 'salary', 'status', 'offer_validity']
    list_filter = ['status', 'offer_validity', 'created_at']
    search_fields = ['job_application__candidate__email', 'position']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(JobAnalytics)
class JobAnalyticsAdmin(admin.ModelAdmin):
    list_display = ['job', 'total_views', 'total_applications', 'conversion_rate', 'average_time_to_hire']
    list_filter = ['updated_at']
    search_fields = ['job__title', 'job__company__name']
    readonly_fields = ['updated_at']


@admin.register(RecruiterAnalytics)
class RecruiterAnalyticsAdmin(admin.ModelAdmin):
    list_display = ['recruiter', 'offers_made', 'offers_accepted', 'avg_rating', 'avg_time_to_hire']
    list_filter = ['updated_at']
    search_fields = ['recruiter__user__email', 'recruiter__company__name']
    readonly_fields = ['updated_at']


@admin.register(CandidateAnalytics)
class CandidateAnalyticsAdmin(admin.ModelAdmin):
    list_display = ['candidate', 'total_applications', 'profile_views', 'profile_completion_percentage', 'last_activity']
    list_filter = ['updated_at']
    search_fields = ['candidate__user__email']
    readonly_fields = ['updated_at']
