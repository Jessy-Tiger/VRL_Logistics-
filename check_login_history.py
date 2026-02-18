#!/usr/bin/env python
"""Check login history records in the database"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'vrl_logistics.settings')
django.setup()

from accounts.models import LoginHistory

print("\n" + "="*60)
print("  CUSTOMER LOGIN HISTORY VERIFICATION")
print("="*60 + "\n")

logins = LoginHistory.objects.all().order_by('-login_timestamp')[:10]

if logins.count() == 0:
    print("❌ No login records found in database!\n")
else:
    print(f"✅ Found {logins.count()} login records:\n")
    for i, login in enumerate(logins, 1):
        status = '✅ SUCCESS' if login.is_successful else '❌ FAILED'
        print(f"{i}. {status}")
        print(f"   Email: {login.user.email}")
        print(f"   IP: {login.ip_address}")
        print(f"   Time: {login.login_timestamp}")
        print(f"   Device: {login.device_type}")
        if login.logout_timestamp:
            print(f"   Duration: {login.session_duration} seconds")
        if login.failure_reason:
            print(f"   Reason: {login.failure_reason}")
        print()

print("="*60 + "\n")
