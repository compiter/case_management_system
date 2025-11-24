# ⚖️ E-Portal for Case Management System

A comprehensive web-based case management portal built with Django and MongoDB for managing legal cases, hearings, documents, and communications.

## 🎯 Features

- **Multi-Role System**: Admin, Judge, Lawyer, Litigant, Clerk
- **Case Management**: File, track, and manage cases throughout their lifecycle
- **Hearing Scheduling**: Schedule and manage court hearings with conflict detection
- **Document Management**: Upload and manage case-related documents securely
- **Real-time Notifications**: Email and in-app notifications for case updates
- **Analytics Dashboard**: Comprehensive reports and visualizations for administrators
- **Comments System**: Collaborative discussion threads for each case

## 🛠️ Tech Stack

- **Backend**: Django 5.x
- **Database**: MongoDB (with mongoengine ODM)
- **Frontend**: Bootstrap 5, HTML, CSS, JavaScript
- **Charts**: Chart.js
- **Authentication**: Django built-in (MongoDB-backed)
- **Task Queue**: Celery + Redis (optional)

## 📋 Prerequisites

- Python 3.12+
- MongoDB 6.0+ (local or Atlas)
- Redis (optional, for Celery)
- Git

## 🚀 Installation & Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd prince
```

### 2. Create Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

```bash
copy .env.example .env
```

Edit `.env` with your configuration:
- Set `SECRET_KEY`
- Configure MongoDB connection
- Set email credentials (for notifications)

### 5. Setup MongoDB

**Option A: Local MongoDB**
- Install MongoDB Community Server
- Start MongoDB service
- Database will be created automatically

**Option B: MongoDB Atlas (Cloud)**
- Create free account at https://www.mongodb.com/cloud/atlas
- Create cluster and get connection string
- Update `MONGODB_URI` in `.env`

### 6. Run Migrations & Create Indexes

```bash
python manage.py migrate
python manage.py create_indexes  # Custom command to create MongoDB indexes
```

### 7. Create Superuser

```bash
python manage.py createsuperuser
```

### 8. Run Development Server

```bash
python manage.py runserver
```

Visit: http://localhost:8000

## 👥 User Roles & Access

| Role      | Capabilities                                                      |
| --------- | ----------------------------------------------------------------- |
| **Admin** | User management, case assignment, system analytics                |
| **Judge** | View assigned cases, schedule hearings, upload judgments          |
| **Lawyer**| File cases, upload documents, track case status                   |
| **Litigant** | View case status, upload supporting documents, receive updates |
| **Clerk** | Verify filings, approve documents, assist in case management      |

## 📁 Project Structure

```
prince/
├── case_management/         # Main Django app
│   ├── models.py           # MongoDB models
│   ├── views.py            # View functions
│   ├── urls.py             # URL routing
│   ├── forms.py            # Django forms
│   ├── decorators.py       # Role-based decorators
│   └── utils.py            # Utility functions
├── templates/              # HTML templates
│   ├── base.html
│   ├── auth/
│   ├── cases/
│   ├── hearings/
│   └── dashboard/
├── static/                 # CSS, JS, images
│   ├── css/
│   ├── js/
│   └── images/
├── media/                  # Uploaded files
├── portal_project/         # Django project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── requirements.txt
├── .env.example
└── README.md
```

## 🔐 Security Features

- ✅ CSRF Protection
- ✅ XSS Prevention
- ✅ File upload validation
- ✅ Role-based access control
- ✅ Password hashing (Django default)
- ✅ Secure file storage
- ✅ Input sanitization

## 📊 Database Collections

- `users` - User accounts and profiles
- `cases` - Case information and tracking
- `hearings` - Hearing schedules
- `documents` - Document metadata
- `comments` - Case discussion threads
- `notifications` - User notifications

## 🎨 Screenshots

*(Add screenshots here after deployment)*

## 📝 API Endpoints (Optional REST API)

- `/api/cases/` - List/Create cases
- `/api/cases/<id>/` - Retrieve/Update/Delete case
- `/api/hearings/` - Manage hearings
- `/api/documents/` - Document management

## 🧪 Testing

```bash
python manage.py test
```

## 🚀 Deployment

### Production Checklist

1. Set `DEBUG=False` in `.env`
2. Configure `ALLOWED_HOSTS`
3. Use MongoDB Atlas for database
4. Configure AWS S3 for file storage
5. Set up SSL certificate
6. Configure email service
7. Set strong `SECRET_KEY`

### Deployment Options

- **AWS EC2**: Full control, scalable
- **Render**: Easy deployment, free tier available
- **Railway**: Modern, simple deployment
- **PythonAnywhere**: Good for small projects

## 📖 Documentation

Detailed documentation for each module:
- [User Management](docs/user_management.md)
- [Case Filing](docs/case_filing.md)
- [Hearing Scheduling](docs/hearings.md)
- [Document Management](docs/documents.md)

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## 📄 License

This project is licensed under the MIT License.

## 👨‍💻 Developer

Developed as part of case management system modernization initiative.

## 📧 Contact

For issues and queries, please open an issue on GitHub.

---

**Built with ❤️ using Django & MongoDB**

## 🔁 One-click Deploy (Render)

This repository includes a `render.yaml` manifest and a `Procfile` to make deploying to Render straightforward.

Quick steps:

1. Push this repository to GitHub.
2. On Render, choose "New -> Blueprint" and connect your GitHub repo, or create a new Web Service and select "Deploy from Repo".
3. If using the `render.yaml`, Render will pick up the service configuration automatically. Otherwise set the build command to:

```
pip install -r requirements.txt
```

and the start command to:

```
gunicorn portal_project.wsgi --log-file -
```

4. Add the required environment variables in Render's Dashboard (Settings -> Environment):
- `SECRET_KEY`
- `MONGODB_URI` (use MongoDB Atlas connection string) or set `MONGODB_HOST`, `MONGODB_PORT`, `MONGODB_NAME` for self-hosted Mongo
- `DEBUG` (set to `False` in production)
- `ALLOWED_HOSTS` (comma-separated)
5. (Optional) Configure persistent file storage (S3) and update `DEFAULT_FILE_STORAGE` for media files.

Render will build the project using `runtime.txt` (Python 3.12) and run the web service using Gunicorn.

If you prefer container-based deploys, add the provided Dockerfile (not included by default) and use Render's Docker options.
