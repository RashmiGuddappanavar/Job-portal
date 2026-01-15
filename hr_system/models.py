"""
HR System Models - Core data models for the HR and recruitment management system
"""
from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
from accounts.models import User


# ============================================================================
# COMPANY & INDUSTRY MODELS
# ============================================================================

class Industry(models.Model):
    """Industry classification for companies and jobs"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    icon = models.ImageField(upload_to='industries/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['name']
        verbose_name_plural = 'Industries'
    
    def __str__(self):
        return self.name


class Company(models.Model):
    """Company/Organization model"""
    COMPANY_SIZE_CHOICES = [
        ('startup', '1-50 employees'),
        ('small', '51-200 employees'),
        ('medium', '201-1000 employees'),
        ('large', '1000-10000 employees'),
        ('enterprise', '10000+ employees'),
    ]
    
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField()
    logo = models.ImageField(upload_to='company_logos/')
    website = models.URLField(blank=True, null=True)
    industry = models.ForeignKey(Industry, on_delete=models.SET_NULL, null=True)
    company_size = models.CharField(max_length=20, choices=COMPANY_SIZE_CHOICES)
    location = models.CharField(max_length=255)
    founded_year = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(1800)])
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    is_verified = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Companies'
    
    def __str__(self):
        return self.name
    
    def get_job_count(self):
        """Get total active jobs for this company"""
        return self.jobs.filter(status='published').count()


# ============================================================================
# USER PROFILE MODELS
# ============================================================================

class Skill(models.Model):
    """Skill/Technology model"""
    SKILL_CATEGORY_CHOICES = [
        ('technical', 'Technical'),
        ('programming', 'Programming Language'),
        ('framework', 'Framework'),
        ('tool', 'Tool'),
        ('soft', 'Soft Skill'),
        ('language', 'Language'),
    ]
    
    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=20, choices=SKILL_CATEGORY_CHOICES)
    description = models.TextField(blank=True)
    icon = models.ImageField(upload_to='skills/', blank=True, null=True)
    popularity = models.IntegerField(default=0, help_text="Relative popularity score")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-popularity', 'name']
    
    def __str__(self):
        return self.name


class UserProfile(models.Model):
    """Extended user profile for all roles"""
    ROLE_CHOICES = [
        ('job_seeker', 'Job Seeker'),
        ('recruiter', 'Recruiter'),
        ('employer', 'Employer'),
        ('admin', 'Administrator'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    company = models.ForeignKey(Company, on_delete=models.SET_NULL, null=True, blank=True)
    profile_image = models.ImageField(upload_to='profiles/', blank=True, null=True)
    bio = models.TextField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    location = models.CharField(max_length=255, blank=True)
    years_experience = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['user', 'role']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.role}"


class EmployerProfile(models.Model):
    """Employer/HR specific profile"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='employer_profile')
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='employers')
    department = models.CharField(max_length=100, blank=True)
    designation = models.CharField(max_length=100)
    can_post_jobs = models.BooleanField(default=True)
    is_approved = models.BooleanField(default=False)
    approval_date = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.email} - {self.company.name}"
    
    def get_total_jobs_posted(self):
        """Total jobs posted by this employer"""
        return self.jobs.count()
    
    def get_total_applications(self):
        """Total applications received by this employer"""
        return JobApplication.objects.filter(employer=self).count()


class RecruiterProfile(models.Model):
    """Recruiter specific profile"""
    SPECIALIZATION_CHOICES = [
        ('technology', 'Technology'),
        ('sales', 'Sales'),
        ('finance', 'Finance'),
        ('hr', 'HR/Admin'),
        ('marketing', 'Marketing'),
        ('operations', 'Operations'),
        ('other', 'Other'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='recruiter_profile')
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='recruiters')
    specialization = models.CharField(max_length=20, choices=SPECIALIZATION_CHOICES)
    assigned_positions = models.TextField(help_text="Comma-separated job titles")
    performance_score = models.FloatField(default=0, validators=[MinValueValidator(0), MaxValueValidator(5)])
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.email} - {self.company.name}"
    
    def get_assigned_jobs_count(self):
        """Count of jobs assigned to this recruiter"""
        return self.assigned_jobs.count()
    
    def get_applications_reviewed_count(self):
        """Total applications reviewed by recruiter"""
        return JobApplication.objects.filter(recruiter=self).exclude(status='applied').count()


class CandidateProfile(models.Model):
    """Job seeker/Candidate profile"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='candidate_profile')
    headline = models.CharField(max_length=255, blank=True, help_text="Professional headline")
    summary = models.TextField(blank=True)
    location = models.CharField(max_length=255, blank=True)
    current_company = models.CharField(max_length=255, blank=True)
    current_title = models.CharField(max_length=255, blank=True)
    years_experience = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    education_history = models.ManyToManyField('Education', blank=True, related_name='candidates_education')
    experience_history = models.ManyToManyField('Experience', blank=True, related_name='candidates_experience')
    skills = models.ManyToManyField(Skill, blank=True)
    certifications = models.TextField(blank=True)
    portfolio_url = models.URLField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    is_open_to_work = models.BooleanField(default=False)
    job_preferences = models.JSONField(default=dict, blank=True)  # Salary range, location, job type
    profile_completion = models.IntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(100)])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.user.email
    
    def calculate_profile_completion(self):
        """Calculate profile completion percentage"""
        fields = [
            self.headline,
            self.summary,
            self.location,
            self.current_title,
            self.years_experience,
            self.phone,
        ]
        completed = sum(1 for field in fields if field)
        completion_percent = int((completed / len(fields)) * 100)
        self.profile_completion = completion_percent
        self.save()
        return completion_percent
    
    def get_applications_count(self):
        """Total applications by candidate"""
        return JobApplication.objects.filter(candidate=self.user).count()
    
    def get_shortlisted_count(self):
        """Jobs where candidate was shortlisted"""
        return JobApplication.objects.filter(
            candidate=self.user,
            status='shortlisted'
        ).count()


class Education(models.Model):
    """Candidate education history"""
    candidate = models.ForeignKey(CandidateProfile, on_delete=models.CASCADE)
    school = models.CharField(max_length=255)
    degree = models.CharField(max_length=100)
    field = models.CharField(max_length=100)
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-end_date']
    
    def __str__(self):
        return f"{self.degree} - {self.school}"


class Experience(models.Model):
    """Candidate work experience"""
    EMPLOYMENT_TYPE_CHOICES = [
        ('full_time', 'Full-time'),
        ('part_time', 'Part-time'),
        ('contract', 'Contract'),
        ('internship', 'Internship'),
        ('freelance', 'Freelance'),
    ]
    
    candidate = models.ForeignKey(CandidateProfile, on_delete=models.CASCADE)
    company = models.CharField(max_length=255)
    title = models.CharField(max_length=255)
    employment_type = models.CharField(max_length=20, choices=EMPLOYMENT_TYPE_CHOICES)
    location = models.CharField(max_length=255, blank=True)
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    current_role = models.BooleanField(default=False)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-end_date', '-start_date']
    
    def __str__(self):
        return f"{self.title} at {self.company}"


# ============================================================================
# ENHANCED JOB MODEL
# ============================================================================

class Job(models.Model):
    """Enhanced job posting model"""
    JOB_TYPE_CHOICES = [
        ('full_time', 'Full-time'),
        ('part_time', 'Part-time'),
        ('contract', 'Contract'),
        ('internship', 'Internship'),
        ('freelance', 'Freelance'),
    ]
    
    LOCATION_TYPE_CHOICES = [
        ('on_site', 'On-Site'),
        ('remote', 'Remote'),
        ('hybrid', 'Hybrid'),
    ]
    
    EXPERIENCE_LEVEL_CHOICES = [
        ('entry', 'Entry Level'),
        ('junior', 'Junior (1-3 years)'),
        ('mid', 'Mid-level (3-5 years)'),
        ('senior', 'Senior (5+ years)'),
        ('lead', 'Lead/Manager'),
    ]
    
    JOB_STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('closed', 'Closed'),
        ('on_hold', 'On Hold'),
    ]
    
    # Core fields
    employer = models.ForeignKey(EmployerProfile, on_delete=models.CASCADE, related_name='jobs')
    recruiter = models.ForeignKey(RecruiterProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_jobs')
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='jobs')
    
    # Job details
    title = models.CharField(max_length=300)
    description = models.TextField()
    requirements = models.TextField()
    responsibilities = models.TextField()
    
    # Location & type
    location = models.CharField(max_length=255)
    location_type = models.CharField(max_length=20, choices=LOCATION_TYPE_CHOICES)
    job_type = models.CharField(max_length=20, choices=JOB_TYPE_CHOICES)
    experience_level = models.CharField(max_length=20, choices=EXPERIENCE_LEVEL_CHOICES)
    
    # Compensation
    salary_min = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(0)])
    salary_max = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(0)])
    currency = models.CharField(max_length=10, default='USD')
    
    # Classification
    industry = models.ForeignKey(Industry, on_delete=models.SET_NULL, null=True)
    department = models.CharField(max_length=100)
    skills_required = models.ManyToManyField(Skill)
    
    # Additional info
    benefits = models.TextField(blank=True)
    vacancy_count = models.IntegerField(default=1, validators=[MinValueValidator(1)])
    
    # Status & tracking
    status = models.CharField(max_length=20, choices=JOB_STATUS_CHOICES, default='draft')
    is_featured = models.BooleanField(default=False)
    featured_until = models.DateTimeField(blank=True, null=True)
    
    # Dates
    posted_date = models.DateTimeField(auto_now_add=True)
    close_date = models.DateTimeField()
    updated_at = models.DateTimeField(auto_now=True)
    
    # Analytics (denormalized for performance)
    applications_count = models.IntegerField(default=0)
    views_count = models.IntegerField(default=0)
    
    # Metadata
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        ordering = ['-posted_date']
        indexes = [
            models.Index(fields=['status', 'company']),
            models.Index(fields=['employer', 'status']),
            models.Index(fields=['posted_date']),
        ]
    
    def __str__(self):
        return self.title
    
    def increment_views(self):
        """Increment view count"""
        self.views_count += 1
        self.save(update_fields=['views_count'])
    
    def get_applications(self):
        """Get all applications for this job"""
        return JobApplication.objects.filter(job=self)
    
    def get_shortlisted_count(self):
        """Get count of shortlisted candidates"""
        return JobApplication.objects.filter(job=self, status='shortlisted').count()


# ============================================================================
# APPLICATION & HIRING WORKFLOW MODELS
# ============================================================================

class JobApplication(models.Model):
    """Job application model"""
    STATUS_CHOICES = [
        ('applied', 'Applied'),
        ('reviewed', 'Reviewed'),
        ('shortlisted', 'Shortlisted'),
        ('rejected', 'Rejected'),
        ('selected', 'Selected'),
        ('offer_sent', 'Offer Sent'),
        ('accepted', 'Accepted'),
        ('rejected_offer', 'Rejected Offer'),
        ('joined', 'Joined'),
    ]
    
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    candidate = models.ForeignKey(User, on_delete=models.CASCADE, related_name='job_applications')
    employer = models.ForeignKey(EmployerProfile, on_delete=models.CASCADE)
    recruiter = models.ForeignKey(RecruiterProfile, on_delete=models.SET_NULL, null=True, blank=True)
    
    resume = models.FileField(upload_to='resumes/')
    cover_letter = models.TextField(blank=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='applied')
    rating = models.IntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(5)])
    notes = models.TextField(blank=True)
    
    applied_date = models.DateTimeField(auto_now_add=True)
    status_updated_date = models.DateTimeField(auto_now=True)
    
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        ordering = ['-applied_date']
        unique_together = ['job', 'candidate']
        indexes = [
            models.Index(fields=['status', 'job']),
            models.Index(fields=['candidate', 'status']),
        ]
    
    def __str__(self):
        return f"{self.candidate.email} - {self.job.title}"
    
    def update_status(self, new_status):
        """Update application status"""
        self.status = new_status
        self.status_updated_date = timezone.now()
        self.save()


class Message(models.Model):
    """Messaging system for communication"""
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')
    job_application = models.ForeignKey(JobApplication, on_delete=models.SET_NULL, null=True, blank=True)
    
    subject = models.CharField(max_length=255)
    body = models.TextField()
    is_read = models.BooleanField(default=False)
    archived = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['recipient', 'is_read']),
        ]
    
    def __str__(self):
        return self.subject


class Interview(models.Model):
    """Interview scheduling and tracking"""
    INTERVIEW_TYPE_CHOICES = [
        ('phone', 'Phone Call'),
        ('video', 'Video Call'),
        ('in_person', 'In-Person'),
    ]
    
    INTERVIEW_STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('rescheduled', 'Rescheduled'),
    ]
    
    job_application = models.ForeignKey(JobApplication, on_delete=models.CASCADE, related_name='interviews')
    interviewer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    
    interview_date = models.DateTimeField()
    interview_type = models.CharField(max_length=20, choices=INTERVIEW_TYPE_CHOICES)
    description = models.TextField(blank=True)
    
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=INTERVIEW_STATUS_CHOICES, default='scheduled')
    feedback = models.TextField(blank=True)
    rating = models.IntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(5)])
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-interview_date']
    
    def __str__(self):
        return f"Interview for {self.job_application}"


class Offer(models.Model):
    """Job offer model"""
    OFFER_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('expired', 'Expired'),
        ('withdrawn', 'Withdrawn'),
    ]
    
    job_application = models.ForeignKey(JobApplication, on_delete=models.CASCADE, related_name='offers')
    
    position = models.CharField(max_length=255)
    salary = models.IntegerField(validators=[MinValueValidator(0)])
    currency = models.CharField(max_length=10, default='USD')
    
    start_date = models.DateField()
    benefits = models.TextField(blank=True)
    offer_validity = models.DateTimeField()
    
    status = models.CharField(max_length=20, choices=OFFER_STATUS_CHOICES, default='pending')
    offer_document = models.FileField(upload_to='offers/', blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Offer - {self.job_application}"


# ============================================================================
# ANALYTICS MODELS
# ============================================================================

class JobAnalytics(models.Model):
    """Analytics for individual jobs"""
    job = models.OneToOneField(Job, on_delete=models.CASCADE, related_name='analytics')
    
    total_views = models.IntegerField(default=0)
    total_applications = models.IntegerField(default=0)
    applications_per_day = models.JSONField(default=dict)  # {date: count}
    top_sources = models.JSONField(default=dict)  # {source: count}
    
    conversion_rate = models.FloatField(default=0)  # applications / views
    average_time_to_hire = models.IntegerField(default=0)  # days
    
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Analytics - {self.job.title}"


class RecruiterAnalytics(models.Model):
    """Analytics for individual recruiters"""
    recruiter = models.OneToOneField(RecruiterProfile, on_delete=models.CASCADE, related_name='analytics')
    
    jobs_posted = models.IntegerField(default=0)
    applications_reviewed = models.IntegerField(default=0)
    candidates_shortlisted = models.IntegerField(default=0)
    interviews_conducted = models.IntegerField(default=0)
    offers_made = models.IntegerField(default=0)
    offers_accepted = models.IntegerField(default=0)
    
    avg_rating = models.FloatField(default=0)
    avg_time_to_hire = models.IntegerField(default=0)  # days
    
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Analytics - {self.recruiter.user.email}"


class CandidateAnalytics(models.Model):
    """Analytics for individual candidates"""
    candidate = models.OneToOneField(CandidateProfile, on_delete=models.CASCADE, related_name='analytics')
    
    total_applications = models.IntegerField(default=0)
    profile_views = models.IntegerField(default=0)
    profile_completion_percentage = models.IntegerField(default=0)
    
    last_activity = models.DateTimeField(auto_now=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Analytics - {self.candidate.user.email}"
