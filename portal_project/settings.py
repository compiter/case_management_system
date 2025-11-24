"""
MongoDB-Only Django settings for portal_project.
This configuration removes Django's admin and auth dependencies,
using only MongoDB for all data storage.
"""

from pathlib import Path
from decouple import config
import os
import mongoengine

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = config('SECRET_KEY', default='django-insecure-5hcvc005mvvt-yy6bcyg*_)#ts*3fsnfkuy%x&2bmuo1h5okzu')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = config('DEBUG', default=True, cast=bool)

ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='localhost,127.0.0.1').split(',')

# Application definition - MongoDB Only
INSTALLED_APPS = [
    # Remove Django admin/auth - we don't need them
    # 'django.contrib.admin',       # ❌ Removed
    # 'django.contrib.auth',        # ❌ Removed  
    # 'django.contrib.contenttypes', # ❌ Removed
    'django.contrib.sessions',      # ✅ Keep for session management
    'django.contrib.messages',     # ✅ Keep for flash messages
    'django.contrib.staticfiles',  # ✅ Keep for static files
    # Third-party apps
    'mongoengine',                 # ✅ MongoDB ODM
    # Local apps
    'case_management',            # ✅ Our main app
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    # 'django.contrib.auth.middleware.AuthenticationMiddleware',  # ❌ Removed
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'portal_project.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                # 'django.contrib.auth.context_processors.auth',  # ❌ Removed
                'django.contrib.messages.context_processors.messages',
                'django.template.context_processors.media',
            ],
        },
    },
]

WSGI_APPLICATION = 'portal_project.wsgi.application'

# MongoDB Configuration (PRIMARY DATABASE)
MONGODB_URI = config('MONGODB_URI', default='mongodb://localhost:27017/')
MONGODB_SETTINGS = {
    'db': 'case_management_db',
    'host': MONGODB_URI,
}

# Connect to MongoDB
try:
    mongoengine.connect(**MONGODB_SETTINGS)
    print("✅ Connected to MongoDB successfully!")
except Exception as e:
    print(f"❌ MongoDB connection failed: {e}")

# Remove Django's default database entirely - we don't need it!
# DATABASES = {}  # Empty - no SQLite needed!

# Actually, let's keep a minimal SQLite for sessions only
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'sessions.db',  # Just for sessions
    }
}

# Password validation (still useful for our MongoDB users)
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']

# WhiteNoise configuration
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# Media files
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Custom settings for our MongoDB-only setup
ALLOWED_FILE_EXTENSIONS = ['pdf', 'jpg', 'jpeg', 'png', 'docx', 'doc']
MAX_UPLOAD_SIZE = 10 * 1024 * 1024  # 10MB

# Email configuration (for notifications)
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = config('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='')

# Login/logout redirect URLs (our custom auth system)
LOGIN_REDIRECT_URL = '/dashboard/'
LOGOUT_REDIRECT_URL = '/'
LOGIN_URL = '/auth/login/'

# No Django admin URLs needed!
# ADMIN_URL = None  # We don't need this