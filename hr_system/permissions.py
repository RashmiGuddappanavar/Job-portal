"""
Permissions for HR System
"""

from django.contrib.auth.decorators import user_passes_test
from django.core.exceptions import PermissionDenied
from functools import wraps


def is_employer(user):
    """Check if user is an employer"""
    return hasattr(user, "employer_profile") and user.employer_profile.is_approved


def is_recruiter(user):
    """Check if user is a recruiter"""
    return hasattr(user, "recruiter_profile") and user.recruiter_profile.is_active


def is_candidate(user):
    """Check if user is a job seeker"""
    return hasattr(user, "candidate_profile")


def is_admin_user(user):
    """Check if user is admin"""
    return user.is_staff or user.is_superuser


def employer_required(view_func):
    """Decorator to require employer role"""

    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        if not is_employer(request.user):
            raise PermissionDenied
        return view_func(request, *args, **kwargs)

    return wrapped_view


def recruiter_required(view_func):
    """Decorator to require recruiter role"""

    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        if not is_recruiter(request.user):
            raise PermissionDenied
        return view_func(request, *args, **kwargs)

    return wrapped_view


def candidate_required(view_func):
    """Decorator to require candidate role"""

    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        if not is_candidate(request.user):
            raise PermissionDenied
        return view_func(request, *args, **kwargs)

    return wrapped_view
