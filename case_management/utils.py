"""
Utility functions for the case management system
"""
from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from .models import User, Notification, ActivityLog
from datetime import datetime
import os
from django.conf import settings


def get_client_ip(request):
    """Get client IP address from request"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def log_activity(user, action, description, case=None, request=None):
    """Log user activity"""
    try:
        log = ActivityLog(
            user=user,
            action=action,
            description=description,
            case=case
        )
        
        if request:
            log.ip_address = get_client_ip(request)
            log.user_agent = request.META.get('HTTP_USER_AGENT', '')
        
        log.save()
    except Exception as e:
        print(f"Error logging activity: {e}")


def create_notification(user, title, message, notification_type='general', case=None):
    """Create a notification for a user"""
    try:
        notification = Notification(
            user=user,
            title=title,
            message=message,
            notification_type=notification_type,
            case=case
        )
        notification.save()
        return notification
    except Exception as e:
        print(f"Error creating notification: {e}")
        return None


def notify_case_participants(case, title, message, notification_type='general', exclude_user=None):
    """Notify all participants in a case"""
    participants = set()
    
    # Add filed by
    if case.filed_by:
        participants.add(case.filed_by)
    
    # Add assigned judge
    if case.assigned_judge:
        participants.add(case.assigned_judge)
    
    # Add litigants
    for username in case.litigants:
        try:
            user = User.objects.get(username=username)
            participants.add(user)
        except User.DoesNotExist:
            pass
    
    # Create notifications
    for user in participants:
        if exclude_user and user.username == exclude_user:
            continue
        create_notification(user, title, message, notification_type, case)


def validate_file_upload(file):
    """Validate uploaded file"""
    errors = []
    
    # Check file size
    if file.size > settings.MAX_UPLOAD_SIZE:
        max_mb = settings.MAX_UPLOAD_SIZE / (1024 * 1024)
        errors.append(f"File size exceeds {max_mb}MB limit")
    
    # Check file extension
    ext = os.path.splitext(file.name)[1][1:].lower()
    if ext not in settings.ALLOWED_FILE_EXTENSIONS:
        errors.append(f"File type '.{ext}' is not allowed. Allowed types: {', '.join(settings.ALLOWED_FILE_EXTENSIONS)}")
    
    return errors


def handle_file_upload(file, case_id, username):
    """Handle file upload and return file path"""
    # Create directory structure
    upload_dir = os.path.join(settings.MEDIA_ROOT, 'cases', case_id)
    os.makedirs(upload_dir, exist_ok=True)
    
    # Generate unique filename
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    original_name = file.name
    name, ext = os.path.splitext(original_name)
    filename = f"{name}_{timestamp}{ext}"
    
    # Save file
    file_path = os.path.join(upload_dir, filename)
    with open(file_path, 'wb+') as destination:
        for chunk in file.chunks():
            destination.write(chunk)
    
    # Return relative path for database
    relative_path = os.path.join('cases', case_id, filename)
    return relative_path


def format_case_status(status):
    """Format case status for display"""
    status_map = {
        'filed': 'Filed',
        'under_review': 'Under Review',
        'approved': 'Approved',
        'assigned': 'Assigned',
        'hearing_scheduled': 'Hearing Scheduled',
        'in_progress': 'In Progress',
        'judgment_pending': 'Judgment Pending',
        'closed': 'Closed',
        'dismissed': 'Dismissed',
    }
    return status_map.get(status, status.title())


def get_status_badge_class(status):
    """Get Bootstrap badge class for case status"""
    status_classes = {
        'filed': 'bg-primary',
        'under_review': 'bg-info',
        'approved': 'bg-success',
        'assigned': 'bg-success',
        'hearing_scheduled': 'bg-warning',
        'in_progress': 'bg-warning',
        'judgment_pending': 'bg-warning',
        'closed': 'bg-secondary',
        'dismissed': 'bg-danger',
    }
    return status_classes.get(status, 'bg-secondary')


def get_priority_badge_class(priority):
    """Get Bootstrap badge class for priority"""
    priority_classes = {
        'low': 'bg-secondary',
        'medium': 'bg-info',
        'high': 'bg-warning',
        'urgent': 'bg-danger',
    }
    return priority_classes.get(priority, 'bg-secondary')


def can_user_access_case(user, case):
    """Check if user can access a case"""
    # Admin can access all
    if user.role == 'admin':
        return True
    
    # Judge can access assigned cases
    if user.role == 'judge' and case.assigned_judge and case.assigned_judge.username == user.username:
        return True
    
    # Lawyer who filed can access
    if case.filed_by and case.filed_by.username == user.username:
        return True
    
    # Litigants can access their cases
    if user.username in case.litigants:
        return True
    
    # Clerk can access for verification
    if user.role == 'clerk':
        return True
    
    return False


def send_email_notification(user, subject, message):
    """Send email notification to user"""
    from django.core.mail import send_mail
    from django.conf import settings
    
    try:
        if user.email:
            send_mail(
                subject,
                message,
                settings.EMAIL_HOST_USER,
                [user.email],
                fail_silently=True,
            )
            return True
    except Exception as e:
        print(f"Error sending email: {e}")
    return False
