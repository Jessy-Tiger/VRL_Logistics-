#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'vrl_logistics.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

# Create superuser
try:
    user = User.objects.create_superuser(
        email='admin@vrllogistics.com',
        username='admin',
        first_name='Admin',
        last_name='User',
        password='VRL@123456'
    )
    print(f'✓ Superuser created successfully: {user.email}')
    print(f'  Username: {user.username}')
    print(f'  Role: {user.role}')
except Exception as e:
    print(f'✗ Error creating superuser: {e}')
