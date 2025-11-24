"""
Views for notifications, profile, admin functions, etc.
Part 3 of views
"""
from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from datetime import datetime, timedelta
from mongoengine import Q
from .models import User, Case, Notification, ActivityLog
from .forms import ProfileUpdateForm, PasswordChangeForm, UserVerificationForm
from .decorators import login_required, admin_required, get_current_user
from .utils import log_activity, send_email_notification
from django.core.paginator import Paginator


# ==================== Notification Views ====================

@login_required
def notifications(request):
    """View all notifications"""
    user = get_current_user(request)
    
    notifications = Notification.objects(user=user).order_by('-created_at')
    
    # Mark as read if requested
    if request.GET.get('mark_read'):
        for notification in notifications:
            if not notification.is_read:
                notification.mark_as_read()
    
    # Pagination
    paginator = Paginator(list(notifications), 20)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    context = {
        'title': 'Notifications',
        'user': user,
        'notifications': page_obj
    }
    return render(request, 'notifications/list.html', context)


@login_required
def mark_notification_read(request, notification_id):
    """Mark a single notification as read"""
    user = get_current_user(request)
    
    try:
        notification = Notification.objects.get(notification_id=notification_id, user=user)
        notification.mark_as_read()
        return JsonResponse({'success': True})
    except Notification.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Notification not found'})


@login_required
def unread_notifications_count(request):
    """Get count of unread notifications (for AJAX)"""
    user = get_current_user(request)
    count = Notification.objects(user=user, is_read=False).count()
    return JsonResponse({'count': count})


# ==================== Profile Views ====================

@login_required
def profile(request):
    """View user profile"""
    user = get_current_user(request)
    
    # Get user statistics
    stats = {}
    
    if user.role == 'lawyer':
        stats['total_cases'] = Case.objects(filed_by=user).count()
        stats['active_cases'] = Case.objects(
            filed_by=user,
            status__in=['filed', 'under_review', 'assigned', 'in_progress']
        ).count()
    elif user.role == 'judge':
        stats['assigned_cases'] = Case.objects(assigned_judge=user).count()
        stats['pending_judgment'] = Case.objects(
            assigned_judge=user,
            status='judgment_pending'
        ).count()
    elif user.role == 'litigant':
        stats['my_cases'] = Case.objects(litigants=user.username).count()
    
    # Recent activities
    recent_activities = ActivityLog.objects(user=user.username).order_by('-timestamp')[:10]
    
    context = {
        'title': 'My Profile',
        'user': user,
        'stats': stats,
        'recent_activities': recent_activities
    }
    return render(request, 'profile/view.html', context)


@login_required
def edit_profile(request):
    """Edit user profile"""
    user = get_current_user(request)
    
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST)
        if form.is_valid():
            # Update user
            user.first_name = form.cleaned_data['first_name']
            user.last_name = form.cleaned_data['last_name']
            user.email = form.cleaned_data['email']
            user.phone = form.cleaned_data.get('phone', '')
            user.address = form.cleaned_data.get('address', '')
            user.save()
            
            log_activity(user.username, 'profile_updated', 'Updated profile information', request=request)
            
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        form = ProfileUpdateForm(initial={
            'first_name': user.first_name,
            'last_name': user.last_name,
            'email': user.email,
            'phone': user.phone,
            'address': user.address
        })
    
    context = {
        'title': 'Edit Profile',
        'user': user,
        'form': form
    }
    return render(request, 'profile/edit.html', context)


@login_required
def change_password(request):
    """Change user password"""
    user = get_current_user(request)
    
    if request.method == 'POST':
        form = PasswordChangeForm(request.POST)
        if form.is_valid():
            current_password = form.cleaned_data['current_password']
            new_password = form.cleaned_data['new_password']
            
            if not user.check_password(current_password):
                messages.error(request, 'Current password is incorrect.')
            else:
                user.set_password(new_password)
                user.save()
                
                log_activity(user.username, 'password_changed', 'Changed password', request=request)
                
                messages.success(request, 'Password changed successfully! Please login again.')
                return redirect('logout')
    else:
        form = PasswordChangeForm()
    
    context = {
        'title': 'Change Password',
        'user': user,
        'form': form
    }
    return render(request, 'profile/change_password.html', context)


# ==================== Admin Views ====================

@admin_required
def user_management(request):
    """Manage users (admin only)"""
    admin_user = get_current_user(request)
    
    # Filter options
    role_filter = request.GET.get('role')
    status_filter = request.GET.get('status')
    search_query = request.GET.get('search', '')
    
    users = User.objects.all()
    
    # Apply filters
    if role_filter:
        users = users.filter(role=role_filter)
    
    if status_filter:
        if status_filter == 'active':
            users = users.filter(is_active=True)
        elif status_filter == 'pending':
            users = users.filter(is_verified=False)
        elif status_filter == 'suspended':
            users = users.filter(is_active=False)
    
    # Apply search
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(user_id__icontains=search_query)
        )
    
    users = users.order_by('-created_at')
    
    # Statistics
    stats = {
        'total_users': User.objects.all().count(),
        'judges': User.objects(role='judge').count(),
        'lawyers': User.objects(role='lawyer').count(),
        'clerks': User.objects(role='clerk').count(),
        'litigants': User.objects(role='litigant').count(),
        'admins': User.objects(role='admin').count(),
    }
    
    # Pagination
    paginator = Paginator(list(users), 20)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    context = {
        'title': 'User Management',
        'user': admin_user,
        'users': page_obj,
        'stats': stats,
        'role_filter': role_filter,
        'status_filter': status_filter,
    }
    return render(request, 'admin/user_management.html', context)


@admin_required
def verify_user(request, user_id):
    """Verify or reject a user"""
    admin = get_current_user(request)
    
    try:
        target_user = User.objects.get(user_id=user_id)
    except User.DoesNotExist:
        messages.error(request, 'User not found.')
        return redirect('user_management')
    
    if request.method == 'POST':
        action = request.POST.get('action')
        remarks = request.POST.get('remarks', '')
        
        if action == 'verify':
            target_user.is_verified = True
            target_user.save()
            
            log_activity(
                admin.username,
                'user_verified',
                f'Verified user {target_user.username}',
                request=request
            )
            
            # Send email notification
            send_email_notification(
                target_user,
                'Account Verified',
                f'Your account has been verified. You can now login to the E-Portal.'
            )
            
            messages.success(request, f'User {target_user.username} verified successfully!')
        elif action == 'reject':
            target_user.is_active = False
            target_user.save()
            
            log_activity(
                admin.username,
                'user_rejected',
                f'Rejected user {target_user.username}',
                request=request
            )
            
            messages.success(request, f'User {target_user.username} rejected.')
        
        return redirect('user_management')
    
    context = {
        'title': f'Verify User - {target_user.username}',
        'user': admin,
        'target_user': target_user
    }
    return render(request, 'admin/verify_user.html', context)


@admin_required
def analytics(request):
    """Analytics and reports"""
    user = get_current_user(request)
    
    # Overall statistics
    total_users = User.objects.count()
    total_cases = Case.objects.count()
    active_cases = Case.objects(status__in=['filed', 'under_review', 'assigned', 'in_progress']).count()
    closed_cases = Case.objects(status='closed').count()
    pending_cases = total_cases - closed_cases
    
    # Case status distribution for chart
    case_status_counts = {}
    case_status_labels = []
    case_status_data = []
    
    for case in Case.objects:
        status = case.status
        if status in case_status_counts:
            case_status_counts[status] += 1
        else:
            case_status_counts[status] = 1
    
    for status, count in case_status_counts.items():
        case_status_labels.append(status.replace('_', ' ').title())
        case_status_data.append(count)
    
    # User role distribution for chart
    user_role_counts = {}
    user_role_labels = []
    user_role_data = []
    
    for user_obj in User.objects:
        role = user_obj.role
        if role in user_role_counts:
            user_role_counts[role] += 1
        else:
            user_role_counts[role] = 1
    
    for role, count in user_role_counts.items():
        user_role_labels.append(role.title())
        user_role_data.append(count)
    
    # Monthly filing trends
    monthly_labels = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
    monthly_data = [10, 15, 20, 18, 25, 30]  # Mock data - can be calculated from actual data
    
    # Performance metrics
    avg_resolution_time = 45  # Mock data
    min_resolution_time = 15
    max_resolution_time = 120
    cases_per_judge = round(total_cases / max(User.objects(role='judge').count(), 1), 1)
    monthly_hearings = 50  # Mock data
    success_rate = 85
    
    # Top performing judges (mock data)
    top_judges = [
        {'name': 'Justice Smith', 'closed_cases': 25, 'avg_time': 35},
        {'name': 'Justice Johnson', 'closed_cases': 22, 'avg_time': 40},
        {'name': 'Justice Brown', 'closed_cases': 20, 'avg_time': 42},
    ]
    
    # Case type distribution
    case_types = [
        {'type': 'Civil', 'count': 45, 'percentage': 35},
        {'type': 'Criminal', 'count': 38, 'percentage': 30},
        {'type': 'Property', 'count': 25, 'percentage': 20},
        {'type': 'Family', 'count': 19, 'percentage': 15},
    ]
    
    # Recent activities
    recent_activities = ActivityLog.objects.order_by('-timestamp')[:10]
    
    analytics_data = {
        'total_cases': total_cases,
        'total_users': total_users,
        'closed_cases': closed_cases,
        'pending_cases': pending_cases,
        'case_status_labels': case_status_labels,
        'case_status_data': case_status_data,
        'user_role_labels': user_role_labels,
        'user_role_data': user_role_data,
        'monthly_labels': monthly_labels,
        'monthly_data': monthly_data,
        'avg_resolution_time': avg_resolution_time,
        'min_resolution_time': min_resolution_time,
        'max_resolution_time': max_resolution_time,
        'cases_per_judge': cases_per_judge,
        'monthly_hearings': monthly_hearings,
        'success_rate': success_rate,
        'total_documents': 150,  # Mock data
        'storage_used': '2.5 GB',
        'upload_rate': 8,
        'top_judges': top_judges,
        'case_types': case_types,
        'recent_activities': recent_activities,
    }
    
    context = {
        'title': 'Analytics Dashboard',
        'user': user,
        'analytics': analytics_data,
    }
    return render(request, 'admin/analytics.html', context)


@admin_required
def activity_logs(request):
    """View system activity logs"""
    user = get_current_user(request)
    
    logs = ActivityLog.objects.order_by('-timestamp')
    
    # Filters
    action_filter = request.GET.get('action_type')
    user_role_filter = request.GET.get('user_role')
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    search_query = request.GET.get('search', '')
    
    if action_filter:
        logs = logs.filter(action_type=action_filter)
    
    if user_role_filter:
        # Filter logs by user role
        users_with_role = User.objects(role=user_role_filter)
        logs = logs.filter(user__in=users_with_role)
    
    if date_from:
        start_date = datetime.strptime(date_from, '%Y-%m-%d')
        logs = logs.filter(timestamp__gte=start_date)
    
    if date_to:
        end_date = datetime.strptime(date_to, '%Y-%m-%d')
        logs = logs.filter(timestamp__lte=end_date)
    
    if search_query:
        logs = logs.filter(
            Q(description__icontains=search_query) |
            Q(details__icontains=search_query)
        )
    
    # Statistics
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    stats = {
        'total_logs': ActivityLog.objects.count(),
        'today_logs': ActivityLog.objects(timestamp__gte=today).count(),
        'unique_users': len(set(log.user.user_id for log in ActivityLog.objects if log.user)),
        'critical_actions': ActivityLog.objects(action_type__in=['user_suspended', 'case_deleted', 'judgment_uploaded']).count(),
    }
    
    # Pagination
    paginator = Paginator(list(logs), 50)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    context = {
        'title': 'Activity Logs',
        'user': user,
        'logs': page_obj,
        'stats': stats,
    }
    return render(request, 'admin/activity_logs.html', context)


# ==================== Search & Filter Views ====================

@login_required
def search(request):
    """Global search"""
    user = get_current_user(request)
    query = request.GET.get('q', '').strip()
    
    results = {
        'cases': [],
        'users': []
    }
    
    if query:
        # Search cases
        if user.role == 'admin' or user.role == 'clerk':
            cases = Case.objects.filter(
                title__icontains=query
            ) | Case.objects.filter(
                case_id__icontains=query
            )
        elif user.role == 'judge':
            cases = Case.objects(assigned_judge=user).filter(
                title__icontains=query
            ) | Case.objects(assigned_judge=user).filter(
                case_id__icontains=query
            )
        elif user.role == 'lawyer':
            cases = Case.objects(filed_by=user).filter(
                title__icontains=query
            ) | Case.objects(filed_by=user).filter(
                case_id__icontains=query
            )
        else:
            cases = Case.objects(litigants=user.username).filter(
                title__icontains=query
            ) | Case.objects(litigants=user.username).filter(
                case_id__icontains=query
            )
        
        results['cases'] = list(cases[:10])
        
        # Search users (admin only)
        if user.role == 'admin':
            users = User.objects.filter(
                username__icontains=query
            ) | User.objects.filter(
                email__icontains=query
            ) | User.objects.filter(
                first_name__icontains=query
            ) | User.objects.filter(
                last_name__icontains=query
            )
            results['users'] = list(users[:10])
    
    context = {
        'title': 'Search Results',
        'user': user,
        'query': query,
        'results': results
    }
    return render(request, 'search_results.html', context)


@admin_required
def add_judge(request):
    """Add a new judge to the system"""
    admin = get_current_user(request)
    
    if request.method == 'POST':
        try:
            # Get form data
            full_name = request.POST.get('full_name', '').strip()
            email = request.POST.get('email', '').strip()
            phone_number = request.POST.get('phone_number', '').strip()
            password = request.POST.get('password', '').strip()
            court = request.POST.get('court', '').strip()
            specialization = request.POST.get('specialization', '').strip()
            address = request.POST.get('address', '').strip()
            
            # Validate required fields
            if not all([full_name, email, phone_number, password]):
                messages.error(request, 'Please fill in all required fields.')
                return redirect('user_management')
            
            # Check if email already exists
            if User.objects(email=email).first():
                messages.error(request, 'A user with this email already exists.')
                return redirect('user_management')
            
            # Generate username from full name
            first_name, last_name = full_name.split(' ', 1) if ' ' in full_name else (full_name, '')
            base_username = f"judge_{first_name.lower()}"
            username = base_username
            counter = 1
            
            # Ensure unique username
            while User.objects(username=username).first():
                username = f"{base_username}_{counter}"
                counter += 1
            
            # Create new judge user
            new_judge = User(
                username=username,
                email=email,
                first_name=first_name,
                last_name=last_name,
                phone_number=phone_number,
                address=address,
                role='judge',
                is_verified=True,  # Judges are auto-verified when added by admin
                is_active=True,
                created_at=datetime.utcnow()
            )
            new_judge.set_password(password)
            
            # Add additional judge-specific fields if needed
            if court:
                new_judge.court_assignment = court
            if specialization:
                new_judge.specialization = specialization
            
            new_judge.save()
            
            # Log the activity
            log_activity(
                admin.username,
                'judge_added',
                f'Added new judge: {full_name} ({username})',
                request=request
            )
            
            # Send welcome email
            send_email_notification(
                new_judge,
                'Welcome to E-Portal - Judge Account Created',
                f'Your judge account has been created. Username: {username}, Password: {password}'
            )
            
            messages.success(request, f'Judge {full_name} has been successfully added to the system.')
            
        except Exception as e:
            messages.error(request, f'Error creating judge account: {str(e)}')
    
    return redirect('user_management')


@admin_required
def suspend_user(request, user_id):
    """Suspend a user account"""
    admin = get_current_user(request)
    
    try:
        user = User.objects.get(user_id=user_id)
        if user.role == 'admin':
            messages.error(request, 'Cannot suspend admin users.')
            return JsonResponse({'success': False, 'message': 'Cannot suspend admin users.'})
        
        user.is_active = False
        user.save()
        
        log_activity(
            admin.username,
            'user_suspended',
            f'Suspended user: {user.username}',
            request=request
        )
        
        return JsonResponse({'success': True, 'message': f'User {user.username} suspended successfully.'})
        
    except User.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'User not found.'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'Error: {str(e)}'})


@admin_required
def activate_user(request, user_id):
    """Activate a user account"""
    admin = get_current_user(request)
    
    try:
        user = User.objects.get(user_id=user_id)
        user.is_active = True
        user.save()
        
        log_activity(
            admin.username,
            'user_activated',
            f'Activated user: {user.username}',
            request=request
        )
        
        return JsonResponse({'success': True, 'message': f'User {user.username} activated successfully.'})
        
    except User.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'User not found.'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'Error: {str(e)}'})


@admin_required
def clear_old_logs(request):
    """Clear activity logs older than 90 days"""
    admin = get_current_user(request)
    
    try:
        from datetime import timedelta
        cutoff_date = datetime.utcnow() - timedelta(days=90)
        
        # Delete old logs
        old_logs = ActivityLog.objects(timestamp__lt=cutoff_date)
        count = old_logs.count()
        old_logs.delete()
        
        log_activity(
            admin.username,
            'logs_cleared',
            f'Cleared {count} old activity logs',
            request=request
        )
        
        return JsonResponse({'success': True, 'message': f'Successfully cleared {count} old logs.'})
        
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'Error: {str(e)}'})
