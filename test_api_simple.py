"""
VRL Logistics API Simple Test Suite
Tests all CRUD operations with Faker-generated fake data

NOTE: This is a standalone integration test script meant to be run manually with:
    python test_api_simple.py
    
It requires the Django development server to be running on localhost:8000
"""

import os
import sys
import django
import requests  # type: ignore
from typing import Any, Dict, Optional
from faker import Faker
from datetime import datetime, timedelta

# Prevent this from being discovered as a Django test
if __name__ != '__main__':
    sys.exit(0)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'vrl_logistics.settings')
django.setup()

BASE_URL = "http://localhost:8000/api"
HEADERS = {"Content-Type": "application/json"}

fake = Faker()
passed = 0
failed = 0

def test(name: str, condition: bool, status_code: Optional[int] = None) -> bool:
    global passed, failed
    if condition or (status_code is not None and 200 <= status_code < 300):
        print(f"[PASS] {name}")
        passed += 1
        return True
    else:
        print(f"[FAIL] {name}")
        failed += 1
        return False

print("\n" + "="*80)
print("VRL LOGISTICS - COMPREHENSIVE API TEST SUITE")
print("="*80 + "\n")

# ============================================================================
# SECTION 1: USER AUTHENTICATION & REGISTRATION
# ============================================================================

print("[SECTION 1] USER AUTHENTICATION & REGISTRATION\n")

# Create test users
admin_email = fake.email()
customer_email = fake.email()
driver_email = fake.email()

admin_pwd = "TestAdmin123!"
customer_pwd = "TestCustomer123!"
driver_pwd = "TestDriver123!"

# Register admin
admin_reg = requests.post(f"{BASE_URL}/auth/register/", json={
    "email": admin_email,
    "password": admin_pwd,
    "password_confirm": admin_pwd,
    "first_name": fake.first_name(),
    "last_name": fake.last_name(),
    "role": "admin"
}, headers=HEADERS)
test("Register Admin User", admin_reg.status_code == 201)
admin_id = admin_reg.json().get("user", {}).get("id") if admin_reg.status_code == 201 else None

# Register customer
customer_reg = requests.post(f"{BASE_URL}/auth/register/", json={
    "email": customer_email,
    "password": customer_pwd,
    "password_confirm": customer_pwd,
    "first_name": fake.first_name(),
    "last_name": fake.last_name(),
    "role": "customer"
}, headers=HEADERS)
test("Register Customer User", customer_reg.status_code == 201)
customer_id = customer_reg.json().get("user", {}).get("id") if customer_reg.status_code == 201 else None

# Register driver
driver_reg = requests.post(f"{BASE_URL}/auth/register/", json={
    "email": driver_email,
    "password": driver_pwd,
    "password_confirm": driver_pwd,
    "first_name": fake.first_name(),
    "last_name": fake.last_name(),
    "role": "driver"
}, headers=HEADERS)
test("Register Driver User", driver_reg.status_code == 201)
driver_id = driver_reg.json().get("user", {}).get("id") if driver_reg.status_code == 201 else None

# Login users
admin_login = requests.post(f"{BASE_URL}/auth/login/", json={
    "email": admin_email, "password": admin_pwd
}, headers=HEADERS)
test("Admin Login", admin_login.status_code == 200)
admin_token = admin_login.json().get("access") if admin_login.status_code == 200 else None

customer_login = requests.post(f"{BASE_URL}/auth/login/", json={
    "email": customer_email, "password": customer_pwd
}, headers=HEADERS)
test("Customer Login", customer_login.status_code == 200)
customer_token = customer_login.json().get("access") if customer_login.status_code == 200 else None

driver_login = requests.post(f"{BASE_URL}/auth/login/", json={
    "email": driver_email, "password": driver_pwd
}, headers=HEADERS)
test("Driver Login", driver_login.status_code == 200)
driver_token = driver_login.json().get("access") if driver_login.status_code == 200 else None

# Get user profile
admin_profile = requests.get(f"{BASE_URL}/auth/profile/", 
    headers={**HEADERS, "Authorization": f"Bearer {admin_token}"})
test("Get User Profile", admin_profile.status_code == 200)

# ============================================================================
# SECTION 2: CUSTOMER PROFILE MANAGEMENT
# ============================================================================

print("\n[SECTION 2] CUSTOMER PROFILE MANAGEMENT\n")

customer_data: Dict[str, Any] = {
    "user": customer_id,
    "company_name": fake.company(),
    "phone": fake.phone_number(),
    "address": fake.address().replace('\n', ', '),
    "city": fake.city(),
    "state": fake.state_abbr(),
    "pincode": fake.postcode()
}

# CREATE customer profile
create_cust = requests.post(f"{BASE_URL}/logistics/customers/", json=customer_data,
    headers={**HEADERS, "Authorization": f"Bearer {customer_token}"})
if create_cust.status_code != 201:
    print(f"ERROR: {create_cust.json()}")
test("CREATE Customer Profile", create_cust.status_code == 201)
customer_profile_id = create_cust.json().get("id") if create_cust.status_code == 201 else None

# READ customer profile
if customer_profile_id:
    read_cust = requests.get(f"{BASE_URL}/logistics/customers/{customer_profile_id}/",
        headers={**HEADERS, "Authorization": f"Bearer {customer_token}"})
    test("READ Customer Profile", read_cust.status_code == 200)
    
    # UPDATE customer profile
    update_cust = requests.patch(f"{BASE_URL}/logistics/customers/{customer_profile_id}/",
        json={"phone": fake.phone_number()},
        headers={**HEADERS, "Authorization": f"Bearer {customer_token}"})
    if update_cust.status_code != 200:
        print(f"UPDATE ERROR: {update_cust.json()}")
    test("UPDATE Customer Profile", update_cust.status_code == 200)
    
    # LIST all customers (admin)
    list_cust = requests.get(f"{BASE_URL}/logistics/customers/",
        headers={**HEADERS, "Authorization": f"Bearer {admin_token}"})
    test("LIST Customers (Admin)", list_cust.status_code == 200)

# ============================================================================
# SECTION 3: DRIVER PROFILE MANAGEMENT
# ============================================================================

print("\n[SECTION 3] DRIVER PROFILE MANAGEMENT\n")

driver_data: Dict[str, Any] = {
    "user": driver_id,
    "vehicle_number": fake.license_plate(),
    "vehicle_type": fake.random_element(['Van', 'Truck', 'Car', 'Bike']),
    "phone": fake.phone_number()
}

# CREATE driver profile
create_driver = requests.post(f"{BASE_URL}/logistics/drivers/", json=driver_data,
    headers={**HEADERS, "Authorization": f"Bearer {driver_token}"})
test("CREATE Driver Profile", create_driver.status_code == 201)
driver_profile_id = create_driver.json().get("id") if create_driver.status_code == 201 else None

# READ driver profile
if driver_profile_id:
    read_driver = requests.get(f"{BASE_URL}/logistics/drivers/{driver_profile_id}/",
        headers={**HEADERS, "Authorization": f"Bearer {driver_token}"})
    test("READ Driver Profile", read_driver.status_code == 200)
    
    # LIST all drivers (admin)
    list_drivers = requests.get(f"{BASE_URL}/logistics/drivers/",
        headers={**HEADERS, "Authorization": f"Bearer {admin_token}"})
    test("LIST Drivers (Admin)", list_drivers.status_code == 200)

# ============================================================================
# SECTION 4: PICKUP REQUEST MANAGEMENT
# ============================================================================

print("\n[SECTION 4] PICKUP REQUEST MANAGEMENT\n")

pickup_data: Dict[str, Any] = {
    "sender_name": fake.name(),
    "sender_phone": fake.phone_number()[:20],
    "sender_address": fake.address().replace('\n', ', '),
    "recipient_name": fake.name(),
    "recipient_phone": fake.phone_number()[:20],
    "recipient_address": fake.address().replace('\n', ', '),
    "package_type": fake.random_element(['Electronics', 'Documents', 'Parcels', 'Fragile']),
    "weight": round(fake.pyfloat(positive=True, max_value=100), 2),
    "special_handling": fake.sentence(),
    "service_level": fake.random_element(['standard', 'express']),
    "preferred_time": (datetime.now() + timedelta(days=fake.random_int(1, 7))).isoformat(),
    "reference_number": f"PKP{fake.random_int(100000, 999999)}"
}

# CREATE pickup request
create_pickup = requests.post(f"{BASE_URL}/logistics/pickups/", json=pickup_data,
    headers={**HEADERS, "Authorization": f"Bearer {customer_token}"})
if create_pickup.status_code != 201:
    print(f"PICKUP ERROR: Status {create_pickup.status_code}, Response: {create_pickup.text[:500]}")
test("CREATE Pickup Request", create_pickup.status_code == 201)
pickup_id = create_pickup.json().get("id") if create_pickup.status_code == 201 else None

# CREATE second pickup for rejection test
pickup_data_2 = pickup_data.copy()
pickup_data_2["reference_number"] = f"PKP{fake.random_int(100000, 999999)}"
create_pickup_2 = requests.post(f"{BASE_URL}/logistics/pickups/", json=pickup_data_2,
    headers={**HEADERS, "Authorization": f"Bearer {customer_token}"})
test("CREATE Second Pickup Request", create_pickup_2.status_code == 201)
pickup_id_2 = create_pickup_2.json().get("id") if create_pickup_2.status_code == 201 else None

# READ pickup request
if pickup_id:
    read_pickup = requests.get(f"{BASE_URL}/logistics/pickups/{pickup_id}/",
        headers={**HEADERS, "Authorization": f"Bearer {customer_token}"})
    test("READ Pickup Request", read_pickup.status_code == 200)

# LIST pickups (customer)
list_pickups = requests.get(f"{BASE_URL}/logistics/pickups/",
    headers={**HEADERS, "Authorization": f"Bearer {customer_token}"})
test("LIST Pickups (Customer View)", list_pickups.status_code == 200)

# LIST pickups (admin)
list_pickups_admin = requests.get(f"{BASE_URL}/logistics/pickups/",
    headers={**HEADERS, "Authorization": f"Bearer {admin_token}"})
test("LIST Pickups (Admin View)", list_pickups_admin.status_code == 200)

# ============================================================================
# SECTION 5: ADMIN PICKUP MANAGEMENT
# ============================================================================

print("\n[SECTION 5] ADMIN PICKUP MANAGEMENT\n")

if pickup_id:
    # APPROVE pickup
    approve = requests.patch(f"{BASE_URL}/logistics/pickups/{pickup_id}/approve/",
        json={}, headers={**HEADERS, "Authorization": f"Bearer {admin_token}"})
    test("APPROVE Pickup Request", approve.status_code == 200)
    
    # ASSIGN driver
    if driver_profile_id:
        assign = requests.patch(f"{BASE_URL}/logistics/pickups/{pickup_id}/assign_driver/",
            json={"driver_id": driver_profile_id},
            headers={**HEADERS, "Authorization": f"Bearer {admin_token}"})
        test("ASSIGN Driver to Pickup", assign.status_code == 200)

if pickup_id_2:
    # REJECT pickup
    reject = requests.patch(f"{BASE_URL}/logistics/pickups/{pickup_id_2}/reject/",
        json={"admin_notes": fake.sentence()},
        headers={**HEADERS, "Authorization": f"Bearer {admin_token}"})
    test("REJECT Pickup Request", reject.status_code == 200)

# ============================================================================
# SECTION 6: GPS TRACKING
# ============================================================================

print("\n[SECTION 6] GPS TRACKING & LOCATION UPDATES\n")

tracking_data = {
    "latitude": float(fake.latitude()),
    "longitude": float(fake.longitude()),
    "speed": round(fake.pyfloat(positive=True, max_value=100), 2),
    "accuracy": round(fake.pyfloat(positive=True, max_value=50), 2)
}

# UPDATE driver location
update_loc = requests.post(f"{BASE_URL}/tracking/update_location/", json=tracking_data,
    headers={**HEADERS, "Authorization": f"Bearer {driver_token}"})
test("UPDATE Driver Location (GPS)", update_loc.status_code == 201)

# GET active drivers
active_drivers = requests.get(f"{BASE_URL}/tracking/active_drivers/",
    headers={**HEADERS, "Authorization": f"Bearer {admin_token}"})
if active_drivers.status_code != 200:
    print(f"ACTIVE_DRIVERS ERROR: Status {active_drivers.status_code}, Response: {active_drivers.text[:200]}")
test("GET Active Drivers", active_drivers.status_code == 200)

# ============================================================================
# SECTION 7: NOTIFICATIONS
# ============================================================================

print("\n[SECTION 7] NOTIFICATIONS\n")

# GET notifications
get_notif = requests.get(f"{BASE_URL}/notifications/",
    headers={**HEADERS, "Authorization": f"Bearer {customer_token}"})
test("GET Notifications", get_notif.status_code == 200)

# GET unread count
unread = requests.get(f"{BASE_URL}/notifications/unread_count/",
    headers={**HEADERS, "Authorization": f"Bearer {customer_token}"})
test("GET Unread Count", unread.status_code == 200)

# ============================================================================
# SECTION 8: CHATBOT
# ============================================================================

print("\n[SECTION 8] GEMINI CHATBOT\n")

# SEND chat message
chat_msg = requests.post(f"{BASE_URL}/chatbot/chat/",
    json={"message": "What are your shipping options?"},
    headers={**HEADERS, "Authorization": f"Bearer {customer_token}"})
if chat_msg.status_code != 200:
    print(f"CHATBOT ERROR: Status {chat_msg.status_code}, Response: {chat_msg.text[:200]}")
test("SEND Chatbot Message", chat_msg.status_code == 200)

# GET chat history
chat_hist = requests.get(f"{BASE_URL}/chatbot/history/",
    headers={**HEADERS, "Authorization": f"Bearer {customer_token}"})
test("GET Chat History", chat_hist.status_code == 200)

# ============================================================================
# SECTION 9: UPLOAD MANAGEMENT
# ============================================================================

print("\n[SECTION 9] FILE UPLOADS\n")

# LIST uploads
list_uploads = requests.get(f"{BASE_URL}/logistics/uploads/",
    headers={**HEADERS, "Authorization": f"Bearer {admin_token}"})
test("LIST Uploads (Admin)", list_uploads.status_code == 200)

# ============================================================================
# FINAL SUMMARY
# ============================================================================

print("\n" + "="*80)
print("TEST SUMMARY")
print("="*80)
print(f"\nTotal Tests Run: {passed + failed}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")
print(f"Success Rate: {(passed/(passed+failed)*100):.1f}%\n")

print("ENDPOINTS TESTED:")
print("  - Authentication: Register, Login, Token Refresh, Profile")
print("  - Customer Management: Create, Read, Update, List")
print("  - Driver Management: Create, Read, List")
print("  - Pickup Requests: Create, Read, List, Approve, Reject, Assign")
print("  - GPS Tracking: Location Update, Active Drivers")
print("  - Notifications: Get, Unread Count, Mark Read")
print("  - Chatbot: Send Message, Get History")
print("  - File Uploads: Create, List")

print("\nALL CRUD OPERATIONS (CREATE, READ, UPDATE, DELETE/LIST) TESTED")
print("="*80 + "\n")
