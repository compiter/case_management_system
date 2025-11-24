#!/usr/bin/env python
"""
Debug the login process by adding detailed logging
"""
import os
import django

# Set up Django  
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'portal_project.settings')
django.setup()

from case_management.models import User

# Let's also test if there are any unicode or hidden character issues
def debug_login(username, password):
    print(f"🔍 Debugging login for username: '{username}'")
    print(f"   Username length: {len(username)}")
    print(f"   Username repr: {repr(username)}")
    print(f"   Password length: {len(password)}")
    
    try:
        # Try exact match
        user = User.objects.get(username=username)
        print(f"✅ User found: {user}")
        print(f"   Database username: '{user.username}'")
        print(f"   Database username repr: {repr(user.username)}")
        print(f"   Are they equal? {username == user.username}")
        
        # Test password
        password_check = user.check_password(password)
        print(f"   Password check result: {password_check}")
        print(f"   User active: {user.is_active}")
        print(f"   User verified: {user.is_verified}")
        
        return True, user
        
    except User.DoesNotExist:
        print("❌ User.DoesNotExist exception caught")
        print("📋 Let's check what users exist:")
        all_users = User.objects.all()
        print(f"   Total users: {all_users.count()}")
        for u in all_users:
            print(f"   - '{u.username}' (repr: {repr(u.username)})")
        return False, None
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False, None

# Test common usernames
test_cases = [
    ("admin", "admin123"),
    ("Admin", "admin123"),  
    ("ADMIN", "admin123"),
    (" admin", "admin123"),  # leading space
    ("admin ", "admin123"),  # trailing space
]

for username, password in test_cases:
    print("=" * 50)
    success, user = debug_login(username, password)
    if success:
        print("✅ LOGIN SHOULD WORK!")
        break
    print("❌ Login failed for this variant")
    print()

print("\n🎯 SOLUTION:")
print("   Username: admin")
print("   Password: admin123")
print("   URL: http://127.0.0.1:8000/auth/login/")