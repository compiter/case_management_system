"""
URL configuration for portal_project - MongoDB Only Version.
This removes Django admin entirely.
"""
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# MongoDB-Only URL patterns - No Django admin needed!
urlpatterns = [
    # Our custom admin is built into the case_management app
    # No need for path('admin/', admin.site.urls)
    path('', include('case_management.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)