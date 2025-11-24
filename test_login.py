#!/usr/bin/env python
import os
import django

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'portal_project.settings')
django.setup()

from case_management.models import User

print("🧪 Testing login query...")
print("=" * 40)

# Test the exact query used in views.py
username = "admin"
password = "admin123"

try:
    # This is the exact line from views.py line 91
    user = User.objects.get(username=username)
    print(f"✅ User found: {user.username}")
    print(f"   Role: {user.role}")
    print(f"   Active: {user.is_active}")
    print(f"   Verified: {user.is_verified}")
    print(f"   Email: {user.email}")
    
    # Test password check
    if user.check_password(password):
        print("✅ Password check passed!")
    else:
        print("❌ Password check failed!")
        
except User.DoesNotExist:
    print(f"❌ User '{username}' not found!")
    print("📋 Available users:")
    for u in User.objects.all():
        print(f"   - {u.username}")
        
except Exception as e:
    print(f"❌ Unexpected error: {e}")
    import traceback
    traceback.print_exc()

print("\n🔍 Testing with different casing...")
try:
    user = User.objects.get(username="ADMIN")  # Test case sensitivity
    print("✅ Found with uppercase")
except:
    print("❌ Case sensitive - must use lowercase 'admin'")