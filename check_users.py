#!/usr/bin/env python
import os
import django

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'portal_project.settings')
django.setup()

from case_management.models import User

print("🔍 Checking MongoDB users...")
print("=" * 50)

try:
    # Check if users exist
    users = User.objects.all()
    print(f"📊 Total users in MongoDB: {users.count()}")
    
    if users.count() == 0:
        print("❌ No users found! Let's create them...")
        
        # Create users
        test_users = [
            {'username': 'admin', 'password': 'admin123', 'role': 'admin', 'email': 'admin@test.com', 'first_name': 'System', 'last_name': 'Admin'},
            {'username': 'judge1', 'password': 'judge123', 'role': 'judge', 'email': 'judge@test.com', 'first_name': 'John', 'last_name': 'Judge'},
            {'username': 'lawyer1', 'password': 'lawyer123', 'role': 'lawyer', 'email': 'lawyer@test.com', 'first_name': 'Sarah', 'last_name': 'Lawyer'},
            {'username': 'litigant1', 'password': 'litigant123', 'role': 'litigant', 'email': 'litigant@test.com', 'first_name': 'Mike', 'last_name': 'Client'},
            {'username': 'clerk1', 'password': 'clerk123', 'role': 'clerk', 'email': 'clerk@test.com', 'first_name': 'Emma', 'last_name': 'Clerk'}
        ]
        
        for user_data in test_users:
            user = User(
                username=user_data['username'],
                email=user_data['email'],
                first_name=user_data['first_name'],
                last_name=user_data['last_name'],
                role=user_data['role'],
                is_verified=True,
                is_active=True
            )
            user.set_password(user_data['password'])
            user.save()
            print(f"✅ Created user: {user_data['username']} ({user_data['role']})")
    else:
        print("📋 Existing users:")
        for user in users:
            print(f"  👤 {user.username} - {user.role} - Active: {user.is_active}")
    
    print("\n🔐 Testing authentication...")
    
    # Test admin login
    test_user = User.objects.filter(username='admin').first()
    if test_user:
        print(f"✅ Found admin user: {test_user.username}")
        if test_user.check_password('admin123'):
            print("✅ Password verification works!")
        else:
            print("❌ Password verification failed!")
    else:
        print("❌ Admin user not found!")
        
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()

print("\n🎯 Login credentials:")
print("  Username: admin")
print("  Password: admin123")
print("  URL: http://127.0.0.1:8000/auth/login/")