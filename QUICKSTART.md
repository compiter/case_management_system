# 🚀 Quick Start Guide - E-Portal Case Management

## ⚡ Get Started in 5 Minutes!

### Step 1: Environment Setup (30 seconds)
```powershell
# Activate virtual environment
venv\Scripts\activate

# Verify installations
python --version  # Should be Python 3.12+
python manage.py check  # Should show "no issues"
```

### Step 2: Configure Database (1 minute)

**Option A: MongoDB Atlas (Recommended - Free Tier)**
1. Go to https://www.mongodb.com/cloud/atlas
2. Click "Try Free" and create account
3. Create a FREE cluster (M0)
4. Click "Connect" → "Connect your application"
5. Copy the connection string
6. Edit `.env` file:
   ```
   MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/case_management_db?retryWrites=true&w=majority
   ```

**Option B: Local MongoDB**
1. Install MongoDB Community: https://www.mongodb.com/try/download/community
2. Start MongoDB service
3. `.env` already configured for localhost

### Step 3: Initialize Django (30 seconds)
```powershell
# Create Django's internal database (SQLite)
python manage.py migrate

# Collect static files
python manage.py collectstatic --noinput
```

### Step 4: Create Admin User (1 minute)
```powershell
# Method 1: Using shell
python manage.py shell
```

Then in the Python shell:
```python
from case_management.models import User
admin = User(
    username='admin',
    email='admin@test.com',
    first_name='System',
    last_name='Admin',
    role='admin',
    is_verified=True,
    is_active=True
)
admin.set_password('admin123')
admin.save()
print(f"✅ Admin created: {admin.username}")
exit()
```

### Step 5: Create Test Users (Optional - 1 minute)
```python
# Run: python manage.py shell

from case_management.models import User

# Create Judge
judge = User(username='judge1', email='judge@test.com', first_name='John', 
             last_name='Judge', role='judge', is_verified=True, is_active=True)
judge.set_password('judge123')
judge.save()

# Create Lawyer
lawyer = User(username='lawyer1', email='lawyer@test.com', first_name='Sarah', 
              last_name='Attorney', role='lawyer', is_verified=True, is_active=True)
lawyer.set_password('lawyer123')
lawyer.save()

# Create Litigant
litigant = User(username='litigant1', email='litigant@test.com', first_name='Mike', 
                last_name='Client', role='litigant', is_verified=True, is_active=True)
litigant.set_password('litigant123')
litigant.save()

# Create Clerk
clerk = User(username='clerk1', email='clerk@test.com', first_name='Emma', 
             last_name='Clerk', role='clerk', is_verified=True, is_active=True)
clerk.set_password('clerk123')
clerk.save()

print("✅ All test users created!")
exit()
```

### Step 6: Run the Server! (10 seconds)
```powershell
python manage.py runserver
```

**🎉 Done! Visit:** http://localhost:8000

---

## 🧪 Test Accounts

| Role | Username | Password | What You Can Do |
|------|----------|----------|-----------------|
| **Admin** | admin | admin123 | Verify users, assign judges, view analytics |
| **Judge** | judge1 | judge123 | View assigned cases, schedule hearings, upload judgments |
| **Lawyer** | lawyer1 | lawyer123 | File cases, upload documents, track status |
| **Litigant** | litigant1 | litigant123 | View case status, upload documents |
| **Clerk** | clerk1 | clerk123 | Verify cases, approve documents |

---

## 📋 Quick Testing Workflow

### 1. Login as Lawyer
- URL: http://localhost:8000/login/
- File a new case
- Upload a document

### 2. Login as Admin
- View the filed case
- Assign it to judge1

### 3. Login as Judge
- View assigned case
- Schedule a hearing
- Add a comment

### 4. Login as Litigant
- View the case (if added as litigant)
- See hearing schedule
- Receive notifications

---

## 🐛 Troubleshooting

### Problem: Can't connect to MongoDB
**Solution:**
- If using Atlas: Check connection string, whitelist IP (0.0.0.0/0)
- If using local: Make sure MongoDB service is running

### Problem: Templates not loading
**Solution:**
```powershell
python manage.py collectstatic --noinput
```

### Problem: Import errors
**Solution:**
```powershell
pip install -r requirements.txt
```

### Problem: "User DoesNotExist" when logging in
**Solution:** Create users using the shell commands in Step 4 above

---

## 🚀 Ready to Deploy?

### Deploy to Render (Free Tier)
1. Push code to GitHub
2. Create MongoDB Atlas cluster (free)
3. Go to https://render.com
4. Click "New" → "Web Service"
5. Connect GitHub repo
6. Set environment variables:
   ```
   SECRET_KEY=your-secret-key
   DEBUG=False
   MONGODB_URI=your-atlas-uri
   ALLOWED_HOSTS=your-app.onrender.com
   ```
7. Deploy! 🚀

---

## 📚 Next Steps

1. ✅ Read `PROJECT_STATUS.md` for complete feature list
2. ✅ Read `README.md` for detailed documentation
3. ✅ Customize `.env` for your environment
4. ✅ Add your own users and test the workflows
5. ✅ Deploy to production when ready

---

## 💡 Pro Tips

- **MongoDB Compass**: Download MongoDB Compass to visually browse your database
- **Environment Variables**: Never commit `.env` to Git (already in .gitignore)
- **Static Files**: Run `collectstatic` after any CSS/JS changes
- **Django Admin**: Access at /admin/ (use Django superuser, not our custom User model)

---

## 🆘 Need Help?

1. Check `PROJECT_STATUS.md` for implementation details
2. Check `README.md` for comprehensive documentation
3. Review code comments in views.py, models.py
4. Check Django error messages in terminal

---

**🎊 Happy Testing! Your Case Management Portal is Ready!**

*Questions? Check the code - it's well-commented and organized!*
