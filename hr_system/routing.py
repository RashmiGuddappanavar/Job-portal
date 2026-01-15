"""
WebSocket routing for HR System real-time features
"""
from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    # Employer dashboard notifications
    re_path(r'ws/employer/(?P<employer_id>\d+)/$', consumers.EmployerConsumer.as_asgi()),

    # Recruiter dashboard notifications
    re_path(r'ws/recruiter/(?P<recruiter_id>\d+)/$', consumers.RecruiterConsumer.as_asgi()),

    # Candidate dashboard notifications
    re_path(r'ws/candidate/(?P<candidate_id>\d+)/$', consumers.CandidateConsumer.as_asgi()),

    # General notifications (admin/system wide)
    re_path(r'ws/notifications/$', consumers.NotificationConsumer.as_asgi()),
]
