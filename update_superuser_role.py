#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'vrl_logistics.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

# Update superuser role to admin
try:
    user = User.objects.get(email='admin@vrllogistics.com')
    user.role = 'admin'
    user.save()
    print(f'✓ Superuser role updated to admin')
    print(f'  Email: {user.email}')
    print(f'  Role: {user.role}')
    print(f'  Is Staff: {user.is_staff}')
    print(f'  Is Superuser: {user.is_superuser}')
except Exception as e:
    print(f'✗ Error updating superuser: {e}')
