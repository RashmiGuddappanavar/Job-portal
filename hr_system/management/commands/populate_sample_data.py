"""
Management command to populate sample data for the HR system
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from hr_system.models import (
    Industry, Company, Skill, UserProfile, EmployerProfile,
    RecruiterProfile, CandidateProfile, Job
)
from accounts.models import User


class Command(BaseCommand):
    help = 'Populate sample data for the HR system'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data for HR system...')

        # Create Industries
        industries_data = [
            {'name': 'Technology', 'description': 'Software, IT, and tech companies'},
            {'name': 'Healthcare', 'description': 'Medical and healthcare services'},
            {'name': 'Finance', 'description': 'Banking, insurance, and financial services'},
            {'name': 'Education', 'description': 'Educational institutions and services'},
            {'name': 'Manufacturing', 'description': 'Manufacturing and industrial companies'},
            {'name': 'Retail', 'description': 'Retail and consumer goods'},
            {'name': 'Consulting', 'description': 'Professional services and consulting'},
        ]

        industries = []
        for industry_data in industries_data:
            industry, created = Industry.objects.get_or_create(
                name=industry_data['name'],
                defaults={'description': industry_data['description']}
            )
            industries.append(industry)
            if created:
                self.stdout.write(f'Created industry: {industry.name}')

        # Create Skills
        skills_data = [
            # Technical
            {'name': 'Python', 'category': 'programming', 'popularity': 95},
            {'name': 'JavaScript', 'category': 'programming', 'popularity': 90},
            {'name': 'Java', 'category': 'programming', 'popularity': 85},
            {'name': 'React', 'category': 'framework', 'popularity': 88},
            {'name': 'Django', 'category': 'framework', 'popularity': 75},
            {'name': 'Node.js', 'category': 'framework', 'popularity': 80},
            {'name': 'SQL', 'category': 'technical', 'popularity': 70},
            {'name': 'AWS', 'category': 'tool', 'popularity': 85},
            {'name': 'Docker', 'category': 'tool', 'popularity': 78},

            # Soft Skills
            {'name': 'Communication', 'category': 'soft', 'popularity': 90},
            {'name': 'Leadership', 'category': 'soft', 'popularity': 85},
            {'name': 'Problem Solving', 'category': 'soft', 'popularity': 88},
            {'name': 'Team Work', 'category': 'soft', 'popularity': 92},

            # Languages
            {'name': 'English', 'category': 'language', 'popularity': 95},
            {'name': 'Spanish', 'category': 'language', 'popularity': 60},
            {'name': 'French', 'category': 'language', 'popularity': 45},
        ]

        skills = []
        for skill_data in skills_data:
            skill, created = Skill.objects.get_or_create(
                name=skill_data['name'],
                defaults={
                    'category': skill_data['category'],
                    'popularity': skill_data['popularity']
                }
            )
            skills.append(skill)
            if created:
                self.stdout.write(f'Created skill: {skill.name}')

        # Create Companies
        companies_data = [
            {
                'name': 'TechCorp Solutions',
                'description': 'Leading technology solutions provider specializing in web and mobile applications.',
                'industry': industries[0],  # Technology
                'company_size': 'medium',
                'location': 'San Francisco, CA',
                'email': 'careers@techcorp.com',
                'website': 'https://techcorp.com',
                'founded_year': 2015,
            },
            {
                'name': 'Global Finance Inc',
                'description': 'International financial services company offering banking and investment solutions.',
                'industry': industries[2],  # Finance
                'company_size': 'large',
                'location': 'New York, NY',
                'email': 'hr@globalfinance.com',
                'website': 'https://globalfinance.com',
                'founded_year': 1998,
            },
            {
                'name': 'HealthFirst Medical',
                'description': 'Healthcare provider focused on patient-centered medical services.',
                'industry': industries[1],  # Healthcare
                'company_size': 'medium',
                'location': 'Boston, MA',
                'email': 'recruitment@healthfirst.com',
                'website': 'https://healthfirst.com',
                'founded_year': 2010,
            },
            {
                'name': 'EduLearn Academy',
                'description': 'Online education platform providing courses in technology and business.',
                'industry': industries[3],  # Education
                'company_size': 'small',
                'location': 'Austin, TX',
                'email': 'joinus@edulearn.com',
                'website': 'https://edulearn.com',
                'founded_year': 2018,
            },
        ]

        companies = []
        for company_data in companies_data:
            company, created = Company.objects.get_or_create(
                name=company_data['name'],
                defaults={
                    'description': company_data['description'],
                    'industry': company_data['industry'],
                    'company_size': company_data['company_size'],
                    'location': company_data['location'],
                    'email': company_data['email'],
                    'website': company_data['website'],
                    'founded_year': company_data['founded_year'],
                    'is_verified': True,
                    'is_active': True,
                }
            )
            companies.append(company)
            if created:
                self.stdout.write(f'Created company: {company.name}')

        # Create sample users and profiles
        users_data = [
            # Employers
            {
                'username': 'john_employer',
                'email': 'john@techcorp.com',
                'first_name': 'John',
                'last_name': 'Smith',
                'role': 'employer',
                'company': companies[0],
            },
            {
                'username': 'sarah_hr',
                'email': 'sarah@globalfinance.com',
                'first_name': 'Sarah',
                'last_name': 'Johnson',
                'role': 'employer',
                'company': companies[1],
            },
            # Recruiters
            {
                'username': 'mike_recruiter',
                'email': 'mike@techcorp.com',
                'first_name': 'Mike',
                'last_name': 'Davis',
                'role': 'recruiter',
                'company': companies[0],
            },
            # Candidates
            {
                'username': 'alice_dev',
                'email': 'alice@email.com',
                'first_name': 'Alice',
                'last_name': 'Brown',
                'role': 'job_seeker',
            },
            {
                'username': 'bob_engineer',
                'email': 'bob@email.com',
                'first_name': 'Bob',
                'last_name': 'Wilson',
                'role': 'job_seeker',
            },
        ]

        for user_data in users_data:
            user, created = User.objects.get_or_create(
                email=user_data['email'],
                defaults={
                    'first_name': user_data['first_name'],
                    'last_name': user_data['last_name'],
                }
            )
            if created:
                user.set_password('password123')
                user.save()

            # Create UserProfile
            profile, created = UserProfile.objects.get_or_create(
                user=user,
                defaults={
                    'role': user_data['role'],
                    'company': user_data.get('company'),
                    'is_verified': True,
                }
            )

            if user_data['role'] == 'employer':
                employer_profile, created = EmployerProfile.objects.get_or_create(
                    user=user,
                    defaults={
                        'company': user_data['company'],
                        'designation': 'HR Manager',
                        'can_post_jobs': True,
                        'is_approved': True,
                    }
                )
                if created:
                    self.stdout.write(f'Created employer profile: {user.email}')

            elif user_data['role'] == 'recruiter':
                recruiter_profile, created = RecruiterProfile.objects.get_or_create(
                    user=user,
                    defaults={
                        'company': user_data['company'],
                        'specialization': 'technology',
                        'assigned_positions': 'Software Engineer, Full Stack Developer',
                        'is_active': True,
                    }
                )
                if created:
                    self.stdout.write(f'Created recruiter profile: {user.email}')

            elif user_data['role'] == 'job_seeker':
                candidate_profile, created = CandidateProfile.objects.get_or_create(
                    user=user,
                    defaults={
                        'headline': f"Experienced {user_data['first_name']} Professional",
                        'location': 'San Francisco, CA',
                        'years_experience': 3,
                        'is_open_to_work': True,
                        'profile_completion': 85,
                    }
                )
                if created:
                    # Add some skills to candidates
                    candidate_profile.skills.add(*skills[:5])
                    self.stdout.write(f'Created candidate profile: {user.email}')

        # Create sample jobs
        jobs_data = [
            {
                'employer': EmployerProfile.objects.get(user__email='john@techcorp.com'),
                'recruiter': RecruiterProfile.objects.get(user__email='mike@techcorp.com'),
                'company': companies[0],
                'title': 'Senior Python Developer',
                'description': 'We are looking for an experienced Python developer to join our team. You will be working on cutting-edge web applications using Django, Flask, and modern Python frameworks.',
                'requirements': '3+ years Python experience, Django knowledge, REST API development, PostgreSQL',
                'responsibilities': 'Design and develop web applications, collaborate with cross-functional teams, mentor junior developers',
                'location': 'San Francisco, CA',
                'job_type': 'full_time',
                'experience_level': 'senior',
                'department': 'Engineering',
                'salary_min': 120000,
                'salary_max': 160000,
                'currency': 'USD',
                'skills_required': [skills[0], skills[4], skills[6]],  # Python, Django, SQL
                'status': 'published',
                'is_featured': True,
            },
            {
                'employer': EmployerProfile.objects.get(user__email='john@techcorp.com'),
                'company': companies[0],
                'title': 'Frontend React Developer',
                'description': 'Join our frontend team to build amazing user interfaces with React, TypeScript, and modern web technologies.',
                'requirements': '2+ years React experience, TypeScript, JavaScript ES6+, CSS/SCSS',
                'responsibilities': 'Develop responsive web applications, collaborate with designers, implement UI/UX designs',
                'location': 'San Francisco, CA',
                'job_type': 'full_time',
                'experience_level': 'mid',
                'department': 'Engineering',
                'salary_min': 90000,
                'salary_max': 120000,
                'currency': 'USD',
                'skills_required': [skills[1], skills[3]],  # JavaScript, React
                'status': 'published',
            },
            {
                'employer': EmployerProfile.objects.get(user__email='sarah@globalfinance.com'),
                'company': companies[1],
                'title': 'Financial Analyst',
                'description': 'We are seeking a detail-oriented Financial Analyst to join our finance team. You will analyze financial data and provide insights to support business decisions.',
                'requirements': 'Bachelor\'s in Finance or related field, Excel proficiency, financial modeling experience',
                'responsibilities': 'Analyze financial statements, create reports, support budgeting process, perform variance analysis',
                'location': 'New York, NY',
                'job_type': 'full_time',
                'experience_level': 'mid',
                'department': 'Finance',
                'salary_min': 70000,
                'salary_max': 90000,
                'currency': 'USD',
                'status': 'published',
            },
            {
                'employer': EmployerProfile.objects.get(user__email='sarah@globalfinance.com'),
                'company': companies[1],
                'title': 'Data Scientist',
                'description': 'Exciting opportunity for a Data Scientist to work with large datasets and build predictive models for our financial products.',
                'requirements': 'MS/PhD in Data Science or related field, Python/R, machine learning, SQL, statistics',
                'responsibilities': 'Build predictive models, analyze customer data, create data visualizations, collaborate with product teams',
                'location': 'New York, NY',
                'job_type': 'full_time',
                'experience_level': 'senior',
                'department': 'Data Science',
                'salary_min': 130000,
                'salary_max': 170000,
                'currency': 'USD',
                'skills_required': [skills[0], skills[6]],  # Python, SQL
                'status': 'published',
                'is_featured': True,
            },
            {
                'employer': EmployerProfile.objects.get(user__email='sarah@globalfinance.com'),
                'company': companies[1],
                'title': 'UX/UI Designer',
                'description': 'Creative opportunity for a UX/UI Designer to design intuitive user experiences for our financial applications.',
                'requirements': '3+ years UX/UI design experience, Figma/Sketch, user research, prototyping',
                'responsibilities': 'Design user interfaces, conduct user research, create wireframes and prototypes, collaborate with developers',
                'location': 'New York, NY',
                'job_type': 'full_time',
                'experience_level': 'mid',
                'department': 'Design',
                'salary_min': 80000,
                'salary_max': 110000,
                'currency': 'USD',
                'status': 'published',
            },
            {
                'company': companies[2],
                'title': 'Registered Nurse',
                'description': 'Join our healthcare team as a Registered Nurse. Provide compassionate care to patients in a modern medical facility.',
                'requirements': 'RN license, BLS certification, 2+ years experience preferred',
                'responsibilities': 'Provide patient care, administer medications, collaborate with healthcare team, maintain patient records',
                'location': 'Boston, MA',
                'job_type': 'full_time',
                'experience_level': 'mid',
                'department': 'Nursing',
                'salary_min': 75000,
                'salary_max': 95000,
                'currency': 'USD',
                'status': 'published',
            },
        ]

        for job_data in jobs_data:
            skills_required = job_data.pop('skills_required', [])
            job_data['close_date'] = timezone.now() + timedelta(days=30)
            job = Job.objects.create(**job_data)
            if skills_required:
                job.skills_required.set(skills_required)
            job.save()
            self.stdout.write(f'Created job: {job.title}')

        self.stdout.write(self.style.SUCCESS('Successfully populated sample data for HR system!'))
        self.stdout.write('Created:')
        self.stdout.write(f'  - {len(industries)} industries')
        self.stdout.write(f'  - {len(skills)} skills')
        self.stdout.write(f'  - {len(companies)} companies')
        self.stdout.write(f'  - {len(users_data)} users with profiles')
        self.stdout.write(f'  - {len(jobs_data)} jobs')
