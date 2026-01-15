"""
Test suite for HR System
"""
import json
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from rest_framework.test import APITestCase
from rest_framework import status

from .models import (
    Company, Skill, Job, JobApplication, Interview, Offer,
    EmployerProfile, RecruiterProfile, CandidateProfile
)

User = get_user_model()


class HRSystemTestCase(TestCase):
    """Base test case with common setup"""

    def setUp(self):
        """Set up test data"""
        # Create users
        self.admin_user = User.objects.create_superuser(
            username='admin',
            email='admin@test.com',
            password='admin123',
            first_name='Admin',
            last_name='User'
        )

        self.employer_user = User.objects.create_user(
            username='employer',
            email='employer@test.com',
            password='employer123',
            first_name='John',
            last_name='Employer'
        )

        self.recruiter_user = User.objects.create_user(
            username='recruiter',
            email='recruiter@test.com',
            password='recruiter123',
            first_name='Jane',
            last_name='Recruiter'
        )

        self.candidate_user = User.objects.create_user(
            username='candidate',
            email='candidate@test.com',
            password='candidate123',
            first_name='Bob',
            last_name='Candidate'
        )

        # Create company
        self.company = Company.objects.create(
            name='Test Company',
            description='A test company',
            industry=Company.Industry.TECHNOLOGY,
            company_size=Company.CompanySize.MEDIUM,
            location='San Francisco, CA',
            email='hr@testcompany.com'
        )

        # Create profiles
        self.employer_profile = EmployerProfile.objects.create(
            user=self.employer_user,
            company=self.company
        )

        self.recruiter_profile = RecruiterProfile.objects.create(
            user=self.recruiter_user,
            company=self.company,
            specialization='Technology'
        )

        self.candidate_profile = CandidateProfile.objects.create(
            user=self.candidate_user,
            headline='Software Developer',
            summary='Experienced software developer',
            location='San Francisco, CA',
            current_title='Senior Developer',
            years_experience=5
        )

        # Create job
        self.job = Job.objects.create(
            employer=self.employer_profile,
            recruiter=self.recruiter_profile,
            company=self.company,
            title='Senior Python Developer',
            description='We are looking for a senior Python developer...',
            requirements='5+ years of Python experience',
            location='San Francisco, CA',
            job_type='full-time',
            experience_level='senior',
            salary_min=120000,
            salary_max=160000,
            currency='USD',
            vacancy_count=1,
            status='published'
        )

        # Create application
        self.application = JobApplication.objects.create(
            job=self.job,
            candidate=self.candidate_user,
            employer=self.employer_profile,
            recruiter=self.recruiter_profile,
            status='applied'
        )


class ModelTests(HRSystemTestCase):
    """Test HR System models"""

    def test_company_creation(self):
        """Test company model creation"""
        self.assertEqual(self.company.name, 'Test Company')
        self.assertEqual(self.company.industry, Company.Industry.TECHNOLOGY)
        self.assertEqual(self.company.company_size, Company.CompanySize.MEDIUM)

    def test_job_creation(self):
        """Test job model creation"""
        self.assertEqual(self.job.title, 'Senior Python Developer')
        self.assertEqual(self.job.employer, self.employer_profile)
        self.assertEqual(self.job.company, self.company)
        self.assertEqual(self.job.status, 'published')

    def test_application_creation(self):
        """Test job application creation"""
        self.assertEqual(self.application.job, self.job)
        self.assertEqual(self.application.candidate, self.candidate_user)
        self.assertEqual(self.application.status, 'applied')

    def test_profile_relationships(self):
        """Test user profile relationships"""
        self.assertEqual(self.employer_profile.user, self.employer_user)
        self.assertEqual(self.employer_profile.company, self.company)

        self.assertEqual(self.recruiter_profile.user, self.recruiter_user)
        self.assertEqual(self.recruiter_profile.company, self.company)

        self.assertEqual(self.candidate_profile.user, self.candidate_user)


class ViewTests(HRSystemTestCase):
    """Test HR System views"""

    def setUp(self):
        super().setUp()
        self.client = Client()

    def test_employer_dashboard_access(self):
        """Test employer dashboard access"""
        self.client.login(username='employer', password='employer123')
        response = self.client.get(reverse('hr_system:employer_dashboard'))
        self.assertEqual(response.status_code, 200)

    def test_recruiter_dashboard_access(self):
        """Test recruiter dashboard access"""
        self.client.login(username='recruiter', password='recruiter123')
        response = self.client.get(reverse('hr_system:recruiter_dashboard'))
        self.assertEqual(response.status_code, 200)

    def test_candidate_dashboard_access(self):
        """Test candidate dashboard access"""
        self.client.login(username='candidate', password='candidate123')
        response = self.client.get(reverse('hr_system:candidate_dashboard'))
        self.assertEqual(response.status_code, 200)

    def test_unauthorized_dashboard_access(self):
        """Test unauthorized dashboard access"""
        # Try to access employer dashboard without login
        response = self.client.get(reverse('hr_system:employer_dashboard'))
        self.assertEqual(response.status_code, 302)  # Redirect to login


class APITests(APITestCase):
    """Test HR System API"""

    def setUp(self):
        super().setUp()
        # Create test data (reuse from HRSystemTestCase)
        test_case = HRSystemTestCase()
        test_case.setUp()

        # Copy test data to self
        self.admin_user = test_case.admin_user
        self.employer_user = test_case.employer_user
        self.recruiter_user = test_case.recruiter_user
        self.candidate_user = test_case.candidate_user
        self.company = test_case.company
        self.employer_profile = test_case.employer_profile
        self.recruiter_profile = test_case.recruiter_profile
        self.candidate_profile = test_case.candidate_profile
        self.job = test_case.job
        self.application = test_case.application

    def test_api_login(self):
        """Test API login endpoint"""
        url = reverse('hr_system:api_login')
        data = {
            'username': 'employer',
            'password': 'employer123'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_api_login_invalid_credentials(self):
        """Test API login with invalid credentials"""
        url = reverse('hr_system:api_login')
        data = {
            'username': 'employer',
            'password': 'wrongpassword'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_jobs_api_list(self):
        """Test jobs API list"""
        url = reverse('hr_system:job-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreater(len(response.data), 0)

    def test_job_application_api(self):
        """Test job application API"""
        # First login to get token
        login_url = reverse('hr_system:api_login')
        login_data = {
            'username': 'employer',
            'password': 'employer123'
        }
        login_response = self.client.post(login_url, login_data, format='json')
        token = login_response.data['access']

        # Test applications list
        url = reverse('hr_system:jobapplication-list')
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_employer_stats_api(self):
        """Test employer stats API"""
        # Login as employer
        login_url = reverse('hr_system:api_login')
        login_data = {
            'username': 'employer',
            'password': 'employer123'
        }
        login_response = self.client.post(login_url, login_data, format='json')
        token = login_response.data['access']

        # Get employer stats
        url = reverse('hr_system:employer_stats')
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('total_jobs', response.data)
        self.assertIn('total_applications', response.data)


class PermissionTests(HRSystemTestCase):
    """Test HR System permissions"""

    def setUp(self):
        super().setUp()
        self.client = Client()

    def test_employer_permission_required(self):
        """Test employer permission decorator"""
        # Try to access employer dashboard as candidate
        self.client.login(username='candidate', password='candidate123')
        response = self.client.get(reverse('hr_system:employer_dashboard'))
        self.assertEqual(response.status_code, 302)  # Should redirect

    def test_recruiter_permission_required(self):
        """Test recruiter permission decorator"""
        # Try to access recruiter dashboard as candidate
        self.client.login(username='candidate', password='candidate123')
        response = self.client.get(reverse('hr_system:recruiter_dashboard'))
        self.assertEqual(response.status_code, 302)  # Should redirect

    def test_candidate_permission_required(self):
        """Test candidate permission decorator"""
        # Try to access candidate dashboard as employer
        self.client.login(username='employer', password='employer123')
        response = self.client.get(reverse('hr_system:candidate_dashboard'))
        self.assertEqual(response.status_code, 302)  # Should redirect


class SignalTests(HRSystemTestCase):
    """Test HR System signals"""

    def test_job_application_signal(self):
        """Test job application signal updates analytics"""
        # Create a new application
        new_application = JobApplication.objects.create(
            job=self.job,
            candidate=self.candidate_user,
            employer=self.employer_profile,
            recruiter=self.recruiter_profile,
            status='applied'
        )

        # Check if job applications_count was updated
        self.job.refresh_from_db()
        self.assertEqual(self.job.applications_count, 1)

    def test_application_status_update_signal(self):
        """Test application status update signal"""
        # Update application status
        self.application.status = 'shortlisted'
        self.application.save()

        # Refresh from database
        self.application.refresh_from_db()
        self.assertEqual(self.application.status, 'shortlisted')


class IntegrationTests(HRSystemTestCase):
    """Integration tests for complete workflows"""

    def setUp(self):
        super().setUp()
        self.client = Client()

    def test_complete_job_application_workflow(self):
        """Test complete job application workflow"""
        # 1. Job is posted (already done in setUp)

        # 2. Candidate applies (already done in setUp)
        self.assertEqual(self.application.status, 'applied')

        # 3. Employer reviews application
        self.client.login(username='employer', password='employer123')
        # In a real scenario, this would be done via the admin interface or API
        self.application.status = 'reviewed'
        self.application.save()

        self.application.refresh_from_db()
        self.assertEqual(self.application.status, 'reviewed')

        # 4. Schedule interview
        interview = Interview.objects.create(
            job_application=self.application,
            interview_date=timezone.now() + timedelta(days=7),
            interviewer=self.recruiter_user
        )

        # 5. Update application status to shortlisted
        self.application.status = 'shortlisted'
        self.application.save()

        self.application.refresh_from_db()
        self.assertEqual(self.application.status, 'shortlisted')

        # 6. Send offer
        offer = Offer.objects.create(
            job_application=self.application,
            position=self.job.title,
            salary=self.job.salary_max,
            currency=self.job.currency
        )

        # 7. Candidate accepts offer
        self.application.status = 'accepted'
        self.application.save()

        self.application.refresh_from_db()
        self.assertEqual(self.application.status, 'accepted')

    def test_multiple_candidates_workflow(self):
        """Test workflow with multiple candidates"""
        # Create another candidate
        candidate2_user = User.objects.create_user(
            username='candidate2',
            email='candidate2@test.com',
            password='candidate123',
            first_name='Alice',
            last_name='Developer'
        )

        candidate2_profile = CandidateProfile.objects.create(
            user=candidate2_user,
            headline='Full Stack Developer',
            summary='Passionate full stack developer',
            location='San Francisco, CA',
            current_title='Mid-level Developer',
            years_experience=3
        )

        # Second candidate applies
        application2 = JobApplication.objects.create(
            job=self.job,
            candidate=candidate2_user,
            employer=self.employer_profile,
            recruiter=self.recruiter_profile,
            status='applied'
        )

        # Check both applications exist
        applications = JobApplication.objects.filter(job=self.job)
        self.assertEqual(applications.count(), 2)

        # Shortlist first candidate, reject second
        self.application.status = 'shortlisted'
        self.application.save()

        application2.status = 'rejected'
        application2.save()

        # Verify statuses
        self.application.refresh_from_db()
        application2.refresh_from_db()

        self.assertEqual(self.application.status, 'shortlisted')
        self.assertEqual(application2.status, 'rejected')
