"""
API URL routing for HR System
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Create a router for ViewSets
router = DefaultRouter()
router.register(r'companies', views.CompanyViewSet)
router.register(r'skills', views.SkillViewSet)
router.register(r'jobs', views.JobViewSet)
router.register(r'applications', views.JobApplicationViewSet)
router.register(r'interviews', views.InterviewViewSet)
router.register(r'offers', views.OfferViewSet)
router.register(r'messages', views.MessageViewSet)

# API URL patterns
api_urlpatterns = [
    # Authentication endpoints
    path('auth/login/', views.login_view, name='api_login'),
    path('auth/logout/', views.logout_view, name='api_logout'),

    # Dashboard statistics endpoints
    path('stats/employer/', views.employer_stats, name='employer_stats'),
    path('stats/recruiter/', views.recruiter_stats, name='recruiter_stats'),
    path('stats/candidate/', views.candidate_stats, name='candidate_stats'),

    # Analytics endpoints
    path('analytics/job/<int:job_id>/', views.job_analytics, name='job_analytics'),
    path('analytics/recruiter/<int:recruiter_id>/', views.recruiter_analytics, name='recruiter_analytics'),
    path('analytics/candidate/<int:candidate_id>/', views.candidate_analytics, name='candidate_analytics'),

    # Notification endpoints
    path('notifications/check/', views.notifications_check, name='notifications_check'),
    path('notifications/send/', views.send_notification, name='send_notification'),
]

# Include router URLs
api_urlpatterns += router.urls

# Final URL patterns
urlpatterns = [
    path('', include(api_urlpatterns)),
]
