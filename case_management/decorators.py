"""
Custom decorators for role-based access control
"""
from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from .models import User


def login_required(view_func):
    """Require user to be logged in"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if 'user_id' not in request.session:
            messages.warning(request, 'Please login to access this page.')
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapper


def role_required(*allowed_roles):
    """Require user to have one of the specified roles"""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if 'user_id' not in request.session:
                messages.warning(request, 'Please login to access this page.')
                return redirect('login')
            
            try:
                user = User.objects.get(user_id=request.session['user_id'])
                if user.role not in allowed_roles:
                    messages.error(request, 'You do not have permission to access this page.')
                    return redirect('dashboard')
            except User.DoesNotExist:
                messages.error(request, 'User not found.')
                return redirect('login')
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def admin_required(view_func):
    """Require user to be an admin"""
    return role_required('admin')(view_func)


def judge_required(view_func):
    """Require user to be a judge"""
    return role_required('judge', 'admin')(view_func)


def lawyer_required(view_func):
    """Require user to be a lawyer"""
    return role_required('lawyer', 'admin')(view_func)


def clerk_required(view_func):
    """Require user to be a clerk"""
    return role_required('clerk', 'admin')(view_func)


def verified_user_required(view_func):
    """Require user to be verified"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if 'user_id' not in request.session:
            messages.warning(request, 'Please login to access this page.')
            return redirect('login')
        
        try:
            user = User.objects.get(user_id=request.session['user_id'])
            if not user.is_verified:
                messages.warning(request, 'Your account is pending verification.')
                return redirect('pending_verification')
        except User.DoesNotExist:
            messages.error(request, 'User not found.')
            return redirect('login')
        
        return view_func(request, *args, **kwargs)
    return wrapper


def get_current_user(request):
    """Get current logged in user from session"""
    if 'user_id' in request.session:
        try:
            return User.objects.get(user_id=request.session['user_id'])
        except User.DoesNotExist:
            return None
    return None
