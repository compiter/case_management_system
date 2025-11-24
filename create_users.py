"""
Create test users for the E-Portal Case Management System
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'portal_project.settings')
django.setup()

from case_management.models import User

def create_test_users():
    """Create test users for all roles"""
    
    users_data = [
        {
            'username': 'admin',
            'email': 'admin@eportal.com',
            'password': 'admin123',
            'first_name': 'System',
            'last_name': 'Administrator',
            'role': 'admin',
            'phone': '+1234567890',
            'address': '123 Admin Street, City'
        },
        {
            'username': 'judge1',
            'email': 'judge@eportal.com',
            'password': 'judge123',
            'first_name': 'John',
            'last_name': 'Smith',
            'role': 'judge',
            'phone': '+1234567891',
            'address': '456 Court Avenue, City'
        },
        {
            'username': 'lawyer1',
            'email': 'lawyer@eportal.com',
            'password': 'lawyer123',
            'first_name': 'Sarah',
            'last_name': 'Johnson',
            'role': 'lawyer',
            'phone': '+1234567892',
            'address': '789 Legal Plaza, City'
        },
        {
            'username': 'litigant1',
            'email': 'litigant@eportal.com',
            'password': 'litigant123',
            'first_name': 'Mike',
            'last_name': 'Williams',
            'role': 'litigant',
            'phone': '+1234567893',
            'address': '321 Main Street, City'
        },
        {
            'username': 'clerk1',
            'email': 'clerk@eportal.com',
            'password': 'clerk123',
            'first_name': 'Emma',
            'last_name': 'Davis',
            'role': 'clerk',
            'phone': '+1234567894',
            'address': '654 Office Road, City'
        }
    ]
    
    print("\n" + "="*60)
    print("Creating Test Users for E-Portal Case Management")
    print("="*60 + "\n")
    
    for user_data in users_data:
        # Check if user already exists
        existing_user = User.objects(username=user_data['username']).first()
        if existing_user:
            print(f"⚠️  User '{user_data['username']}' already exists. Skipping...")
            continue
        
        # Create new user
        password = user_data.pop('password')
        user = User(
            **user_data,
            is_verified=True,
            is_active=True
        )
        user.set_password(password)
        user.save()
        
        print(f"✅ Created: {user.username} ({user.role}) - Password: {password}")
    
    print("\n" + "="*60)
    print("User Creation Complete!")
    print("="*60 + "\n")

if __name__ == '__main__':
    try:
        create_test_users()
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
