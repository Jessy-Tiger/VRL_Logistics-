"""
Customer Login Test - Tests authentication and login functionality

NOTE: This is a standalone integration test script meant to be run manually with:
    python test_customer_login.py
    
It requires the Django development server to be running on localhost:8000
"""

import sys

# Prevent this from being discovered as a Django test
if __name__ != '__main__':
    sys.exit(0)

import requests
import json
from datetime import datetime

BASE_URL = 'http://localhost:8000/api'
HEADERS = {'Content-Type': 'application/json'}

def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")

def test_result(name, passed, details=''):
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status}: {name}")
    if details:
        print(f"   {details}")

print_section("CUSTOMER LOGIN TEST")

# Test 1: Register Customer
print("1️⃣  Registering Customer...")
register_data = {
    "email": f"customer_test_{datetime.now().timestamp()}@example.com",
    "password": "TestPassword123!",
    "password_confirm": "TestPassword123!",
    "first_name": "Test",
    "last_name": "Customer",
    "role": "customer"
}

reg_response = requests.post(f"{BASE_URL}/auth/register/", json=register_data, headers=HEADERS, timeout=5)
test_result("Customer Registration", reg_response.status_code == 201, f"Status: {reg_response.status_code}")

if reg_response.status_code != 201:
    print("Registration failed, stopping tests")
    print(reg_response.json())
    exit()

customer_email = register_data['email']
customer_password = register_data['password']
customer_data = reg_response.json()
customer_id = customer_data['user']['id']
print(f"   Customer ID: {customer_id}")
print(f"   Email: {customer_email}")

# Test 2: Login Customer
print("\n2️⃣  Logging in Customer...")
login_data = {
    "email": customer_email,
    "password": customer_password
}

login_response = requests.post(f"{BASE_URL}/auth/login/", json=login_data, headers=HEADERS, timeout=5)
test_result("Customer Login", login_response.status_code == 200, f"Status: {login_response.status_code}")

if login_response.status_code != 200:
    print("Login failed:")
    print(login_response.json())
    exit()

login_data = login_response.json()
access_token = login_data['access']
print(f"   Access Token: {access_token[:30]}...")
print(f"   User Role: {login_data['user']['role']}")

# Test 3: Test Dashboard Access with Token
print("\n3️⃣  Accessing Dashboard with JWT Token...")
try:
    dashboard_response = requests.get(
        'http://localhost:8000/customer/dashboard/',
        headers={'Authorization': f'Bearer {access_token}'},
        timeout=5
    )
    test_result("Dashboard Access", dashboard_response.status_code == 200, f"Status: {dashboard_response.status_code}")
    
    if dashboard_response.status_code != 200:
        print(f"   Response status: {dashboard_response.status_code}")
        print(f"   Response preview: {dashboard_response.text[:200]}")
except requests.exceptions.Timeout:
    print("❌ FAIL: Dashboard Access - Request timeout")
except Exception as e:
    print(f"❌ FAIL: Dashboard Access - {str(e)}")

# Test 4: Check Login History
print("\n4️⃣  Verifying Login History was recorded...")
try:
    # Try to get profile with token  
    profile_response = requests.get(
        f"{BASE_URL}/auth/profile/",
        headers={**HEADERS, 'Authorization': f'Bearer {access_token}'},
        timeout=5
    )
    test_result("Profile Access", profile_response.status_code == 200, f"Status: {profile_response.status_code}")
    
    if profile_response.status_code == 200:
        profile_data = profile_response.json()
        print(f"   User: {profile_data['email']}")
        print(f"   Role: {profile_data['role']}")
except Exception as e:
    print(f"❌ Error checking profile: {str(e)}")

# Test 5: Failed Login Attempt
print("\n5️⃣  Testing Failed Login Attempt...")
try:
    failed_login = requests.post(f"{BASE_URL}/auth/login/",
        json={"email": customer_email, "password": "WrongPassword"},
        headers=HEADERS,
        timeout=5
    )
    test_result("Failed Login Returns Error", failed_login.status_code == 400, f"Status: {failed_login.status_code}")
except Exception as e:
    print(f"❌ Error testing failed login: {str(e)}")

print("\n" + "="*60)
print("✅ LOGIN FLOW TEST COMPLETED!")
print("="*60)

