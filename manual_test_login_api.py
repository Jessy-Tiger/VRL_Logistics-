#!/usr/bin/env python
"""
Login API Test - Tests authentication endpoints

NOTE: This is a standalone integration test script meant to be run manually with:
    python test_login_api.py
    
It requires the Django development server to be running on localhost:8000
"""

import sys

# Prevent this from being discovered as a Django test
if __name__ != '__main__':
    sys.exit(0)

import requests
import json

BASE_URL = 'http://localhost:8000'

# Test credentials
test_user = {
    'email': 'admin@vrllogistics.com',
    'password': 'VRL@123456'
}

print("=" * 60)
print("Testing VRL Logistics Login API")
print("=" * 60)

# Test 1: Login
print("\n1. Testing Login Endpoint...")
login_url = f'{BASE_URL}/api/auth/login/'
try:
    response = requests.post(login_url, json=test_user)
    print(f"   Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"   ✓ Login successful!")
        print(f"     - User Email: {data.get('user', {}).get('email')}")
        print(f"     - User Role: {data.get('user', {}).get('role')}")
        print(f"     - Access Token: {data.get('access')[:50]}...")
        
        # Store access token for next request
        access_token = data.get('access')
    else:
        print(f"   ✗ Login failed!")
        print(f"   Response: {response.text}")
except Exception as e:
    print(f"   ✗ Error: {e}")
    exit(1)

# Test 2: Use token to access protected endpoint
print("\n2. Testing Protected Endpoint (User Profile)...")
profile_url = f'{BASE_URL}/api/auth/profile/'
headers = {
    'Authorization': f'Bearer {access_token}',
    'Content-Type': 'application/json'
}

try:
    response = requests.get(profile_url, headers=headers)
    print(f"   Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"   ✓ Profile access successful!")
        print(f"     - Email: {data.get('email')}")
        print(f"     - Role: {data.get('role')}")
        print(f"     - Is Active: {data.get('is_active')}")
    else:
        print(f"   ✗ Profile access failed!")
        print(f"   Response: {response.text}")
except Exception as e:
    print(f"   ✗ Error: {e}")

print("\n" + "=" * 60)
print("All tests completed!")
print("=" * 60)
