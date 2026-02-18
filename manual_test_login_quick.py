#!/usr/bin/env python
"""
Quick test to verify customer login is working
"""
"""
Quick Login Test - Fast authentication test

NOTE: This is a standalone integration test script meant to be run manually with:
    python test_login_quick.py
    
It requires the Django development server to be running on localhost:8000
"""

import sys

# Prevent this from being discovered as a Django test
if __name__ != '__main__':
    sys.exit(0)

import requests
import json
from datetime import datetime
import sys

BASE_URL = 'http://localhost:8000/api'
HEADERS = {'Content-Type': 'application/json'}

def test(name, condition, details=''):
    if condition:
        print(f"✅ {name}")
        if details:
            print(f"   {details}")
    else:
        print(f"❌ {name}")
        if details:
            print(f"   {details}")
    return condition

print("\n" + "="*60)
print("  CUSTOMER LOGIN FUNCTIONALITY TEST")
print("="*60 + "\n")

all_passed = True

# Step 1: Register
print("Step 1: Register Customer")
try:
    reg = requests.post(
        f"{BASE_URL}/auth/register/",
        json={
            "email": f"test_{datetime.now().timestamp()}@test.com",
            "password": "Test1234!",
            "password_confirm": "Test1234!",
            "first_name": "John",
            "last_name": "Doe",
            "role": "customer"
        },
        headers=HEADERS,
        timeout=5
    )
    email = reg.json()['user']['email'] if reg.status_code == 201 else None
    password = "Test1234!"
    all_passed &= test("Registration", reg.status_code == 201, f"Email: {email}")
except Exception as e:
    all_passed &= test("Registration", False, str(e))
    sys.exit(1)

# Step 2: Login
print("\nStep 2: Login Customer")
try:
    login = requests.post(
        f"{BASE_URL}/auth/login/",
        json={"email": email, "password": password},
        headers=HEADERS,
        timeout=5
    )
    token = login.json().get('access') if login.status_code == 200 else None
    all_passed &= test("Login", login.status_code == 200, f"Token: {token[:20] if token else 'None'}...")
except Exception as e:
    all_passed &= test("Login", False, str(e))
    sys.exit(1)

# Step 3: Access Dashboard
print("\nStep 3: Access Dashboard with JWT Token")
try:
    dashboard = requests.get(
        'http://localhost:8000/customer/dashboard/',
        headers={'Authorization': f'Bearer {token}'},
        timeout=5
    )
    all_passed &= test("Dashboard Access", dashboard.status_code == 200, f"Status: {dashboard.status_code}")
except Exception as e:
    all_passed &= test("Dashboard Access", False, str(e))

# Step 4: Get User Profile
print("\nStep 4: Get User Profile via API")
try:
    profile = requests.get(
        f"{BASE_URL}/auth/profile/",
        headers={**HEADERS, 'Authorization': f'Bearer {token}'},
        timeout=5
    )
    all_passed &= test("Profile Access", profile.status_code == 200, f"Email: {profile.json().get('email')}")
except Exception as e:
    all_passed &= test("Profile Access", False, str(e))

# Step 5: Test Failed Login
print("\nStep 5: Test Failed Login Attempt")
try:
    failed = requests.post(
        f"{BASE_URL}/auth/login/",
        json={"email": email, "password": "WrongPassword"},
        headers=HEADERS,
        timeout=5
    )
    all_passed &= test("Failed Login Error", failed.status_code == 400, f"Status: {failed.status_code}")
except Exception as e:
    all_passed &= test("Failed Login Error", False, str(e))

print("\n" + "="*60)
if all_passed:
    print("✅ ALL TESTS PASSED - CUSTOMER LOGIN IS WORKING!")
else:
    print("⚠️  SOME TESTS FAILED")
print("="*60 + "\n")
