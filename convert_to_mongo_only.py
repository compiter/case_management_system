#!/usr/bin/env python
"""
Convert to MongoDB-Only Mode
This script removes Django's admin dependencies and uses only MongoDB.
"""
import os
import shutil
from pathlib import Path

def convert_to_mongo_only():
    """Convert the project to use only MongoDB"""
    
    print("🔄 Converting to MongoDB-Only mode...")
    
    # Backup current files
    print("📁 Creating backups...")
    shutil.copy('portal_project/settings.py', 'portal_project/settings_backup.py')
    shutil.copy('portal_project/urls.py', 'portal_project/urls_backup.py')
    
    # Replace with MongoDB-only versions
    print("🔄 Updating configuration files...")
    shutil.copy('portal_project/settings_mongo_only.py', 'portal_project/settings.py')
    shutil.copy('portal_project/urls_mongo_only.py', 'portal_project/urls.py')
    
    # Remove admin.py since we don't need Django admin
    admin_file = Path('case_management/admin.py')
    if admin_file.exists():
        with open(admin_file, 'w') as f:
            f.write("""# MongoDB-Only Mode
# No Django admin needed - we use our custom admin interface
# All admin functionality is built into our views and templates
""")
    
    print("✅ Conversion complete!")
    print("\n🎯 **MongoDB-Only Benefits:**")
    print("   ✅ Single database system (MongoDB)")
    print("   ✅ No SQLite dependencies") 
    print("   ✅ Unified user management")
    print("   ✅ Simpler architecture")
    print("   ✅ Custom admin interface only")
    print("\n🚀 **What's Available:**")
    print("   📱 Main App: http://127.0.0.1:8000/")
    print("   🔐 Login: http://127.0.0.1:8000/auth/login/")
    print("   ⚙️  Custom Admin: http://127.0.0.1:8000/admin/ (MongoDB-based)")
    print("   ❌ Django Admin: Removed (not needed)")
    
    print("\n📋 **Test Accounts (MongoDB):**")
    print("   👤 Admin: admin / admin123")
    print("   ⚖️  Judge: judge1 / judge123") 
    print("   🏛️  Lawyer: lawyer1 / lawyer123")
    print("   👨‍💼 Litigant: litigant1 / litigant123")
    print("   📋 Clerk: clerk1 / clerk123")
    
    print("\n💡 **Next Steps:**")
    print("   1. python manage.py runserver")
    print("   2. Visit http://127.0.0.1:8000/")
    print("   3. Login with any test account above")
    print("   4. Everything runs on MongoDB only!")

if __name__ == "__main__":
    convert_to_mongo_only()