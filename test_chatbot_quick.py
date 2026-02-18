#!/usr/bin/env python
"""
Chatbot Quick Test - Tests the chatbot endpoint without server hanging

NOTE: This is a standalone integration test script meant to be run manually with:
    python test_chatbot_quick.py
"""

import os
import django
import sys

# Prevent this from being discovered as a Django test
if __name__ != '__main__':
    sys.exit(0)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'vrl_logistics.settings')
django.setup()

from django.contrib.auth import get_user_model
from notifications.models import ChatHistory
from rest_framework.test import APIRequestFactory  # type: ignore
from typing import Any, cast
# typing not required in this quick test
from rest_framework_simplejwt.tokens import RefreshToken  # type: ignore
from notifications.views import ChatbotViewSet

User = get_user_model()

print("=" * 60)
print("CHATBOT ENDPOINT TEST")
print("=" * 60)

try:
    # Clean up old test user if exists
    User.objects.filter(email='chatbot_quick_test@test.com').delete()
    
    # Create test user
    print("\n1. Creating test user...")
    user = User.objects.create_user(
        username='chatbot_quick_test',
        email='chatbot_quick_test@test.com',
        password='test123456',
        first_name='Test',
        last_name='Bot',
        role='customer'
    )
    print(f"   [OK] User created: {user.email}")
    
    # Get token
    print("\n2. Generating auth token...")
    refresh = RefreshToken.for_user(user)  # type: ignore
    access_token: str = str(refresh.access_token)  # type: ignore
    print(f"   [OK] Token: {access_token[:30]}...")
    
    # Create API request
    print("\n3. Testing chatbot endpoint...")
    from rest_framework.test import force_authenticate  # type: ignore
    factory = APIRequestFactory()  # type: ignore
    request = cast(Any, factory.post(  # type: ignore
        '/api/chatbot/chat/',
        {'message': 'Can you help me with my pickup order?'},
        format='json'
    ))
    force_authenticate(request, user=user)
    
    # Call chatbot
    view = ChatbotViewSet.as_view({'post': 'chat'})
    response = view(request)
    
    print(f"   Status Code: {response.status_code}")
    
    if response.status_code == 200:
        print("   [OK] Chatbot responded successfully!")
        data = response.data
        print(f"   Message: {data.get('message', 'N/A')[:50]}...")
        print(f"   Response: {data.get('response', 'N/A')[:100]}...")
    else:
        print(f"   [ERROR] {response.data}")
    
    # Check chat history
    print("\n4. Checking chat history...")
    history = ChatHistory.objects.filter(user=user).order_by('timestamp')
    print(f"   [OK] Chat history count: {history.count()}")
    for msg in history:
        print(f"      - {msg.sender.upper()}: {msg.message[:50]}...")
    
    print("\n" + "=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)
    
    # Cleanup
    print("\n5. Cleaning up test data...")
    user.delete()
    print("   [OK] Test user deleted")
    
except Exception as e:
    print(f"\n[FAILED] {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
