"""
Dashboard URLs
"""
from django.urls import path
from . import views

app_name = 'dashboards'

urlpatterns = [
    # Employer URLs
    path('employer/', views.employer_dashboard, name='employer-dashboard'),
    path('employer/jobs/', views.employer_jobs, name='employer-jobs'),
    path('employer/applications/', views.employer_applications, name='employer-applications'),
    
    # Recruiter URLs
    path('recruiter/', views.recruiter_dashboard, name='recruiter-dashboard'),
    
    # Candidate URLs
    path('candidate/', views.candidate_dashboard, name='candidate-dashboard'),
    path('candidate/applications/', views.candidate_applications, name='candidate-applications'),
    path('candidate/profile/', views.candidate_profile, name='candidate-profile'),
]
