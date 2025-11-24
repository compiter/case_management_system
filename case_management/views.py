"""
Main views for the Case Management System
"""
from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse, HttpResponse, FileResponse
from django.core.paginator import Paginator
from datetime import datetime, timedelta
from mongoengine import Q
from .models import User, Case, Notification, ActivityLog, Hearing
from .forms import (
    RegistrationForm, LoginForm, CaseFilingForm, DocumentUploadForm,
    HearingScheduleForm, CommentForm, CaseStatusUpdateForm,
    JudgeAssignmentForm, JudgmentForm, ProfileUpdateForm, PasswordChangeForm
)
from .decorators import (
    login_required, role_required, admin_required,
    judge_required, lawyer_required, clerk_required, get_current_user
)
from .utils import (
    log_activity, create_notification, notify_case_participants,
    validate_file_upload, handle_file_upload, can_user_access_case,
    send_email_notification, format_case_status
)
import os
from django.conf import settings


# ==================== Public Views ====================

def home(request):
    """Home page"""
    # Redirect to dashboard if logged in
    if 'user_id' in request.session:
        return redirect('dashboard')
    
    context = {
        'title': 'E-Portal for Case Management'
    }
    return render(request, 'home.html', context)


def register(request):
    """User registration"""
    if 'user_id' in request.session:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            try:
                # Create new user
                user = User(
                    username=form.cleaned_data['username'],
                    email=form.cleaned_data['email'],
                    first_name=form.cleaned_data['first_name'],
                    last_name=form.cleaned_data['last_name'],
                    phone=form.cleaned_data.get('phone', ''),
                    address=form.cleaned_data.get('address', ''),
                    role=form.cleaned_data['role'],
                    is_verified=False  # Requires admin verification
                )
                user.set_password(form.cleaned_data['password'])
                user.save()
                
                messages.success(request, 'Registration successful! Please wait for admin verification.')
                return redirect('login')
            except Exception as e:
                messages.error(request, f'Registration failed: {str(e)}')
    else:
        form = RegistrationForm()
    
    context = {
        'title': 'Register',
        'form': form
    }
    return render(request, 'auth/register.html', context)


def login_view(request):
    """User login"""
    if 'user_id' in request.session:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            
            try:
                user = User.objects.get(username=username)
                
                if not user.is_active:
                    messages.error(request, 'Your account has been deactivated.')
                elif not user.check_password(password):
                    messages.error(request, 'Invalid password.')
                elif not user.is_verified:
                    messages.warning(request, 'Your account is pending verification.')
                else:
                    # Login successful
                    request.session['user_id'] = user.user_id
                    request.session['username'] = user.username
                    request.session['role'] = user.role
                    
                    # Update last login
                    user.last_login = datetime.utcnow()
                    user.save()
                    
                    log_activity(user.username, 'login', f'User logged in', request=request)
                    messages.success(request, f'Welcome back, {user.first_name}!')
                    return redirect('dashboard')
            except User.DoesNotExist:
                messages.error(request, 'Username not found.')
    else:
        form = LoginForm()
    
    context = {
        'title': 'Login',
        'form': form
    }
    return render(request, 'auth/login.html', context)


@login_required
def logout_view(request):
    """User logout"""
    username = request.session.get('username', 'Unknown')
    log_activity(username, 'logout', 'User logged out', request=request)
    
    request.session.flush()
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')


def pending_verification(request):
    """Pending verification page"""
    return render(request, 'auth/pending_verification.html', {'title': 'Pending Verification'})


# ==================== Dashboard Views ====================

@login_required
def dashboard(request):
    """Main dashboard - role-based"""
    user = get_current_user(request)
    
    if not user:
        return redirect('login')
    
    if not user.is_verified:
        return redirect('pending_verification')
    
    # Route to role-specific dashboard
    if user.role == 'admin':
        return admin_dashboard(request)
    elif user.role == 'judge':
        return judge_dashboard(request)
    elif user.role == 'lawyer':
        return lawyer_dashboard(request)
    elif user.role == 'litigant':
        return litigant_dashboard(request)
    elif user.role == 'clerk':
        return clerk_dashboard(request)
    else:
        return render(request, 'dashboard/default.html', {'user': user})


@admin_required
def admin_dashboard(request):
    """Admin dashboard with statistics"""
    user = get_current_user(request)
    
    # Statistics
    total_users = User.objects.count()
    total_cases = Case.objects.count()
    pending_verification = User.objects(is_verified=False).count()
    active_cases = Case.objects(status__in=['filed', 'under_review', 'assigned', 'in_progress']).count()
    closed_cases = Case.objects(status='closed').count()
    
    # Recent cases
    recent_cases = Case.objects.order_by('-filed_date')[:5]
    
    # Pending users
    pending_users = User.objects(is_verified=False).order_by('-date_joined')[:5]
    
    # Recent activities
    recent_activities = ActivityLog.objects.order_by('-timestamp')[:10]
    
    # Cases by type
    case_types = {}
    for case_type, _ in Case.CASE_TYPE_CHOICES:
        count = Case.objects(case_type=case_type).count()
        case_types[case_type] = count
    
    # Cases by status
    case_statuses = {}
    for status, _ in Case.STATUS_CHOICES:
        count = Case.objects(status=status).count()
        case_statuses[status] = count
    
    context = {
        'title': 'Admin Dashboard',
        'user': user,
        'total_users': total_users,
        'total_cases': total_cases,
        'pending_verification': pending_verification,
        'active_cases': active_cases,
        'closed_cases': closed_cases,
        'recent_cases': recent_cases,
        'pending_users': pending_users,
        'recent_activities': recent_activities,
        'case_types': case_types,
        'case_statuses': case_statuses,
    }
    return render(request, 'dashboard/admin.html', context)


@judge_required
def judge_dashboard(request):
    """Judge dashboard"""
    user = get_current_user(request)
    
    # Assigned cases
    assigned_cases = Case.objects(assigned_judge=user).order_by('-last_updated')
    
    # Upcoming hearings
    now = datetime.utcnow()
    upcoming_hearings = []
    todays_hearings = []
    
    for case in assigned_cases:
        next_hearing = case.get_next_hearing()
        if next_hearing:
            upcoming_hearings.append({
                'case': case,
                'hearing': next_hearing
            })
            # Check if hearing is today
            if next_hearing.date.date() == now.date():
                todays_hearings.append({
                    'case': case,
                    'hearing': next_hearing
                })
    
    # Sort by date
    upcoming_hearings.sort(key=lambda x: x['hearing'].date)
    
    # Statistics
    total_assigned = assigned_cases.count()
    pending_judgment = assigned_cases.filter(status='judgment_pending').count()
    closed_this_month = assigned_cases.filter(
        status='closed',
        last_updated__gte=now.replace(day=1)
    ).count()
    
    # Cases requiring action (pending more than 7 days or high priority)
    cases_requiring_action = []
    for case in assigned_cases:
        if (case.status in ['filed', 'pending', 'under_review'] and 
            case.priority in ['high', 'urgent']):
            # Calculate days pending
            days_pending = (now - case.filed_date).days if case.filed_date else 0
            case.days_pending = days_pending
            cases_requiring_action.append(case)
    
    # Recent activities
    recent_activities = ActivityLog.objects(
        user=user.username,
        timestamp__gte=now.replace(hour=0, minute=0, second=0)
    ).order_by('-timestamp')[:5]
    
    # Notifications
    notifications = Notification.objects(user=user, is_read=False).order_by('-created_at')[:5]
    
    # Chart data for status distribution
    status_counts = {}
    for case in assigned_cases:
        status = case.status
        status_counts[status] = status_counts.get(status, 0) + 1
    
    status_labels = list(status_counts.keys())
    status_data = list(status_counts.values())
    
    # Progress data (dummy data for now - can be enhanced)
    progress_labels = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
    progress_data = [5, 8, 12, 10, 15, 18]
    
    context = {
        'title': 'Judge Dashboard',
        'user': user,
        'assigned_cases': assigned_cases[:10],
        'upcoming_hearings': upcoming_hearings[:5],
        'todays_hearings': todays_hearings,
        'cases_requiring_action': cases_requiring_action,
        'recent_activities': recent_activities,
        'total_assigned': total_assigned,
        'pending_judgment': pending_judgment,
        'closed_this_month': closed_this_month,
        'notifications': notifications,
        'status_labels': status_labels,
        'status_data': status_data,
        'progress_labels': progress_labels,
        'progress_data': progress_data,
    }
    return render(request, 'dashboard/judge.html', context)


@lawyer_required
def lawyer_dashboard(request):
    """Lawyer dashboard"""
    user = get_current_user(request)
    
    # Cases filed by lawyer
    filed_cases = Case.objects(filed_by=user).order_by('-filed_date')
    
    # Statistics
    total_cases = filed_cases.count()
    active_cases = filed_cases.filter(status__in=['filed', 'under_review', 'assigned', 'in_progress']).count()
    closed_cases = filed_cases.filter(status='closed').count()
    
    # Upcoming hearings
    now = datetime.utcnow()
    upcoming_hearings = []
    for case in filed_cases:
        next_hearing = case.get_next_hearing()
        if next_hearing:
            upcoming_hearings.append({
                'case': case,
                'hearing': next_hearing
            })
    upcoming_hearings.sort(key=lambda x: x['hearing'].date)
    
    # Notifications
    notifications = Notification.objects(user=user, is_read=False).order_by('-created_at')[:5]
    
    context = {
        'title': 'Lawyer Dashboard',
        'user': user,
        'filed_cases': filed_cases[:10],
        'total_cases': total_cases,
        'active_cases': active_cases,
        'closed_cases': closed_cases,
        'upcoming_hearings': upcoming_hearings[:5],
        'notifications': notifications,
    }
    return render(request, 'dashboard/lawyer.html', context)


@login_required
def litigant_dashboard(request):
    """Litigant dashboard"""
    user = get_current_user(request)
    
    # Cases involving litigant
    my_cases = Case.objects(litigants=user.username).order_by('-filed_date')
    
    # Upcoming hearings
    now = datetime.utcnow()
    upcoming_hearings = []
    for case in my_cases:
        next_hearing = case.get_next_hearing()
        if next_hearing:
            upcoming_hearings.append({
                'case': case,
                'hearing': next_hearing
            })
    upcoming_hearings.sort(key=lambda x: x['hearing'].date)
    
    # Notifications
    notifications = Notification.objects(user=user, is_read=False).order_by('-created_at')[:5]
    
    context = {
        'title': 'Litigant Dashboard',
        'user': user,
        'my_cases': my_cases,
        'upcoming_hearings': upcoming_hearings[:5],
        'notifications': notifications,
    }
    return render(request, 'dashboard/litigant.html', context)


@clerk_required
def clerk_dashboard(request):
    """Clerk dashboard"""
    user = get_current_user(request)
    
    # Cases pending review
    pending_cases = Case.objects(status__in=['filed', 'under_review']).order_by('-filed_date')
    
    # Statistics
    total_pending = pending_cases.count()
    
    # Recent activities
    recent_activities = ActivityLog.objects.order_by('-timestamp')[:10]
    
    context = {
        'title': 'Clerk Dashboard',
        'user': user,
        'pending_cases': pending_cases[:10],
        'total_pending': total_pending,
        'recent_activities': recent_activities,
    }
    return render(request, 'dashboard/clerk.html', context)


# ==================== Case Management Views ====================

@lawyer_required
def file_case(request):
    """File a new case"""
    user = get_current_user(request)
    
    if request.method == 'POST':
        form = CaseFilingForm(request.POST)
        if form.is_valid():
            try:
                # Parse litigants
                litigants_str = form.cleaned_data.get('litigants', '')
                litigants = [l.strip() for l in litigants_str.split(',') if l.strip()]
                
                # Create case
                case = Case(
                    title=form.cleaned_data['title'],
                    description=form.cleaned_data['description'],
                    case_type=form.cleaned_data['case_type'],
                    plaintiff=form.cleaned_data['plaintiff'],
                    defendant=form.cleaned_data['defendant'],
                    priority=form.cleaned_data['priority'],
                    filed_by=user,
                    litigants=litigants,
                    status='filed'
                )
                case.save()
                
                # Log activity
                log_activity(user.username, 'case_filed', f'Filed case: {case.case_id}', case, request)
                
                # Notify admins
                admins = User.objects(role='admin', is_verified=True)
                for admin in admins:
                    create_notification(
                        admin,
                        'New Case Filed',
                        f'Case {case.case_id} has been filed by {user.get_full_name()}',
                        'case_filed',
                        case
                    )
                
                messages.success(request, f'Case {case.case_id} filed successfully!')
                return redirect('case_detail', case_id=case.case_id)
            except Exception as e:
                messages.error(request, f'Error filing case: {str(e)}')
    else:
        form = CaseFilingForm()
    
    context = {
        'title': 'File New Case',
        'form': form,
        'user': user
    }
    return render(request, 'cases/file_case.html', context)


@login_required
def case_list(request):
    """List all accessible cases"""
    user = get_current_user(request)
    
    # Filter based on role
    if user.role == 'admin' or user.role == 'clerk':
        cases = Case.objects.all()
    elif user.role == 'judge':
        cases = Case.objects(assigned_judge=user)
    elif user.role == 'lawyer':
        cases = Case.objects(filed_by=user)
    elif user.role == 'litigant':
        cases = Case.objects(litigants=user.username)
    else:
        cases = Case.objects.none()
    
    # Apply filters
    status_filter = request.GET.get('status')
    case_type_filter = request.GET.get('case_type')
    search_query = request.GET.get('q')
    
    if status_filter:
        cases = cases.filter(status=status_filter)
    
    if case_type_filter:
        cases = cases.filter(case_type=case_type_filter)
    
    if search_query:
        # Use Q objects for OR queries with MongoDB
        cases = cases.filter(
            Q(title__icontains=search_query) | Q(case_id__icontains=search_query)
        )
    
    # Order by date
    cases = cases.order_by('-filed_date')
    
    # Pagination
    paginator = Paginator(list(cases), 20)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    context = {
        'title': 'Cases',
        'user': user,
        'cases': page_obj,
        'case_types': Case.CASE_TYPE_CHOICES,
        'case_statuses': Case.STATUS_CHOICES,
        'current_status': status_filter,
        'current_type': case_type_filter,
        'search_query': search_query,
    }
    return render(request, 'cases/case_list.html', context)
