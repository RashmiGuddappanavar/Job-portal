#!/usr/bin/env python
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jobs.settings')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model

# Use Django test client (no HTTP needed)
client = Client()
User = get_user_model()

# Fetch the login page to get CSRF token
print("=" * 60)
print("Testing Admin Login with Django Test Client")
print("=" * 60)

response = client.get('/admin/login/?next=/admin/')
print(f"\n1. GET /admin/login/ → Status {response.status_code}")
print(f"   CSRF Token in response: {('csrfmiddlewaretoken' in response.content.decode())}")

# Extract CSRF token from response
import re
match = re.search(rb'name="csrfmiddlewaretoken" value="([^"]+)"', response.content)
csrf_token = match.group(1).decode() if match else None
print(f"   CSRF Token found: {bool(csrf_token)}")

# Attempt login
if csrf_token:
    data = {
        'csrfmiddlewaretoken': csrf_token,
        'username': 'abc@gmail.com',
        'password': 'TempPass123!',
        'next': '/admin/'
    }
    login_response = client.post('/admin/login/?next=/admin/', data=data, follow=False)
    print(f"\n2. POST /admin/login/ with credentials")
    print(f"   Status Code: {login_response.status_code}")
    print(f"   Redirect Location: {login_response.get('Location', 'None')}")
    
    if login_response.status_code in (301, 302):
        # Check if redirect goes to admin dashboard
        redirect_path = login_response.get('Location', '')
        print(f"   Login SUCCESS! Redirecting to: {redirect_path}")
    else:
        print(f"   Login FAILED - Status {login_response.status_code}")
        # Show error message if present
        content = login_response.content.decode()
        if 'Please enter the correct' in content:
            print("   Error: 'Please enter the correct email and password' shown")
        elif 'error' in content.lower():
            print("   Error messages found in response")
        else:
            print("   Response snippet:", content[:500])

print("\n" + "=" * 60)
print("Test Complete")
print("=" * 60)
