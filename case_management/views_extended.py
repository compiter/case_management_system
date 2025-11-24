"""
Additional views for case details, documents, hearings, etc.
Part 2 of views - Import this in main views.py
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse, HttpResponse, FileResponse
from datetime import datetime, timedelta
from .models import User, Case, Notification, ActivityLog
from .forms import (
    DocumentUploadForm, HearingScheduleForm, CommentForm,
    CaseStatusUpdateForm, JudgeAssignmentForm, JudgmentForm
)
from .decorators import login_required, get_current_user, admin_required, judge_required
from .utils import (
    log_activity, create_notification, notify_case_participants,
    validate_file_upload, handle_file_upload, can_user_access_case
)
import os
from django.conf import settings


@login_required
def case_detail(request, case_id):
    """View case details"""
    user = get_current_user(request)
    
    try:
        case = Case.objects.get(case_id=case_id)
    except Case.DoesNotExist:
        messages.error(request, 'Case not found.')
        return redirect('case_list')
    
    # Check access permission
    if not can_user_access_case(user, case):
        messages.error(request, 'You do not have permission to view this case.')
        return redirect('case_list')
    
    # Get next hearing
    next_hearing = case.get_next_hearing()
    
    context = {
        'title': f'Case {case.case_id}',
        'user': user,
        'case': case,
        'next_hearing': next_hearing,
        'can_edit': user.role in ['admin', 'clerk'] or (user.role == 'lawyer' and case.filed_by.username == user.username),
        'can_schedule_hearing': user.role in ['admin', 'judge', 'clerk'],
        'can_upload_judgment': user.role in ['admin', 'judge'] and case.assigned_judge and case.assigned_judge.username == user.username,
    }
    return render(request, 'cases/case_detail.html', context)


@login_required
def upload_document(request, case_id):
    """Upload document to case"""
    user = get_current_user(request)
    
    try:
        case = Case.objects.get(case_id=case_id)
    except Case.DoesNotExist:
        messages.error(request, 'Case not found.')
        return redirect('case_list')
    
    # Check access
    if not can_user_access_case(user, case):
        messages.error(request, 'You do not have permission to upload documents to this case.')
        return redirect('case_detail', case_id=case_id)
    
    if request.method == 'POST':
        form = DocumentUploadForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded_file = request.FILES['document']
            
            # Validate file
            errors = validate_file_upload(uploaded_file)
            if errors:
                for error in errors:
                    messages.error(request, error)
            else:
                try:
                    # Handle file upload
                    file_path = handle_file_upload(uploaded_file, case_id, user.username)
                    
                    # Get file info
                    file_name = uploaded_file.name
                    file_type = os.path.splitext(file_name)[1][1:].lower()
                    file_size = uploaded_file.size
                    description = form.cleaned_data.get('description', '')
                    
                    # Add document to case
                    case.add_document(
                        file_name=file_name,
                        file_path=file_path,
                        file_type=file_type,
                        file_size=file_size,
                        uploaded_by=user.username,
                        description=description
                    )
                    
                    # Log activity
                    log_activity(
                        user.username,
                        'document_uploaded',
                        f'Uploaded {file_name} to case {case.case_id}',
                        case,
                        request
                    )
                    
                    # Notify participants
                    notify_case_participants(
                        case,
                        'Document Uploaded',
                        f'{user.get_full_name()} uploaded a document to case {case.case_id}',
                        'document_uploaded',
                        exclude_user=user.username
                    )
                    
                    messages.success(request, 'Document uploaded successfully!')
                    return redirect('case_detail', case_id=case_id)
                except Exception as e:
                    messages.error(request, f'Error uploading document: {str(e)}')
    else:
        form = DocumentUploadForm()
    
    context = {
        'title': f'Upload Document - Case {case_id}',
        'user': user,
        'case': case,
        'form': form
    }
    return render(request, 'cases/upload_document.html', context)


@login_required
def download_document(request, case_id, document_id):
    """Download a document"""
    user = get_current_user(request)
    
    try:
        case = Case.objects.get(case_id=case_id)
    except Case.DoesNotExist:
        messages.error(request, 'Case not found.')
        return redirect('case_list')
    
    # Check access
    if not can_user_access_case(user, case):
        messages.error(request, 'You do not have permission to access this document.')
        return redirect('case_list')
    
    # Find document
    document = None
    for doc in case.documents:
        if doc.document_id == document_id:
            document = doc
            break
    
    if not document:
        messages.error(request, 'Document not found.')
        return redirect('case_detail', case_id=case_id)
    
    # Serve file
    file_path = os.path.join(settings.MEDIA_ROOT, document.file_path)
    
    if os.path.exists(file_path):
        return FileResponse(open(file_path, 'rb'), as_attachment=True, filename=document.file_name)
    else:
        messages.error(request, 'File not found on server.')
        return redirect('case_detail', case_id=case_id)


@login_required
def schedule_hearing(request, case_id):
    """Schedule a hearing for a case"""
    user = get_current_user(request)
    
    # Check permission
    if user.role not in ['admin', 'judge', 'clerk']:
        messages.error(request, 'You do not have permission to schedule hearings.')
        return redirect('case_detail', case_id=case_id)
    
    try:
        case = Case.objects.get(case_id=case_id)
    except Case.DoesNotExist:
        messages.error(request, 'Case not found.')
        return redirect('case_list')
    
    if request.method == 'POST':
        form = HearingScheduleForm(request.POST)
        if form.is_valid():
            try:
                hearing_date = form.cleaned_data['hearing_date']
                location = form.cleaned_data['location']
                remarks = form.cleaned_data.get('remarks', '')
                
                # Check for conflicts if judge assigned
                if case.assigned_judge:
                    # Check other cases of same judge
                    other_cases = Case.objects(assigned_judge=case.assigned_judge)
                    for other_case in other_cases:
                        for hearing in other_case.hearing_history:
                            if hearing.status == 'scheduled':
                                time_diff = abs((hearing.date - hearing_date).total_seconds())
                                if time_diff < 3600:  # 1 hour buffer
                                    messages.warning(request, f'Warning: This hearing may conflict with another hearing at {hearing.date}')
                
                # Add hearing
                case.add_hearing(
                    date=hearing_date,
                    location=location,
                    remarks=remarks,
                    created_by=user.username
                )
                
                # Update case status
                if case.status in ['filed', 'under_review', 'approved', 'assigned']:
                    case.status = 'hearing_scheduled'
                    case.save()
                
                # Log activity
                log_activity(
                    user.username,
                    'hearing_scheduled',
                    f'Scheduled hearing for case {case.case_id} on {hearing_date}',
                    case,
                    request
                )
                
                # Notify participants
                notify_case_participants(
                    case,
                    'Hearing Scheduled',
                    f'A hearing has been scheduled for case {case.case_id} on {hearing_date.strftime("%d %b %Y at %I:%M %p")}',
                    'hearing_scheduled'
                )
                
                messages.success(request, 'Hearing scheduled successfully!')
                return redirect('case_detail', case_id=case_id)
            except Exception as e:
                messages.error(request, f'Error scheduling hearing: {str(e)}')
    else:
        form = HearingScheduleForm()
    
    context = {
        'title': f'Schedule Hearing - Case {case_id}',
        'user': user,
        'case': case,
        'form': form
    }
    return render(request, 'cases/schedule_hearing.html', context)


@login_required
def add_comment(request, case_id):
    """Add a comment to a case"""
    user = get_current_user(request)
    
    try:
        case = Case.objects.get(case_id=case_id)
    except Case.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Case not found'})
    
    # Check access
    if not can_user_access_case(user, case):
        return JsonResponse({'success': False, 'error': 'Access denied'})
    
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment_text = form.cleaned_data['comment']
            
            # Add comment
            case.add_comment(user.username, comment_text)
            
            # Log activity
            log_activity(
                user.username,
                'comment_added',
                f'Added comment to case {case.case_id}',
                case,
                request
            )
            
            # Notify participants (except commenter)
            notify_case_participants(
                case,
                'New Comment',
                f'{user.get_full_name()} added a comment to case {case.case_id}',
                'comment_added',
                exclude_user=user.username
            )
            
            messages.success(request, 'Comment added successfully!')
            return redirect('case_detail', case_id=case_id)
    
    return redirect('case_detail', case_id=case_id)


@admin_required
def assign_judge(request, case_id):
    """Assign a judge to a case"""
    user = get_current_user(request)
    
    try:
        case = Case.objects.get(case_id=case_id)
    except Case.DoesNotExist:
        messages.error(request, 'Case not found.')
        return redirect('case_list')
    
    if request.method == 'POST':
        form = JudgeAssignmentForm(request.POST)
        if form.is_valid():
            try:
                judge_id = form.cleaned_data['judge']
                judge = User.objects.get(user_id=judge_id)
                
                # Assign judge
                case.assigned_judge = judge
                case.status = 'assigned'
                case.save()
                
                # Log activity
                log_activity(
                    user.username,
                    'judge_assigned',
                    f'Assigned judge {judge.username} to case {case.case_id}',
                    case,
                    request
                )
                
                # Notify judge
                create_notification(
                    judge,
                    'Case Assigned',
                    f'You have been assigned to case {case.case_id}: {case.title}',
                    'case_assigned',
                    case
                )
                
                # Notify lawyer
                if case.filed_by:
                    create_notification(
                        case.filed_by,
                        'Judge Assigned',
                        f'Judge {judge.get_full_name()} has been assigned to your case {case.case_id}',
                        'case_assigned',
                        case
                    )
                
                messages.success(request, f'Judge {judge.get_full_name()} assigned successfully!')
                return redirect('case_detail', case_id=case_id)
            except User.DoesNotExist:
                messages.error(request, 'Judge not found.')
    else:
        form = JudgeAssignmentForm()
    
    context = {
        'title': f'Assign Judge - Case {case_id}',
        'user': user,
        'case': case,
        'form': form
    }
    return render(request, 'cases/assign_judge.html', context)


@judge_required
def upload_judgment(request, case_id):
    """Upload judgment for a case"""
    user = get_current_user(request)
    
    try:
        case = Case.objects.get(case_id=case_id)
    except Case.DoesNotExist:
        messages.error(request, 'Case not found.')
        return redirect('case_list')
    
    # Check if user is the assigned judge
    if case.assigned_judge and case.assigned_judge.username != user.username and user.role != 'admin':
        messages.error(request, 'You are not authorized to upload judgment for this case.')
        return redirect('case_detail', case_id=case_id)
    
    if request.method == 'POST':
        form = JudgmentForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                judgment_text = form.cleaned_data['judgment_text']
                
                # Handle file if uploaded
                judgment_file_path = None
                if 'judgment_file' in request.FILES:
                    judgment_file = request.FILES['judgment_file']
                    judgment_file_path = handle_file_upload(judgment_file, case_id, user.username)
                
                # Update case
                case.judgment = judgment_text
                case.judgment_date = datetime.utcnow()
                if judgment_file_path:
                    case.judgment_file = judgment_file_path
                case.status = 'closed'
                case.closed_date = datetime.utcnow()
                case.save()
                
                # Log activity
                log_activity(
                    user.username,
                    'judgment_uploaded',
                    f'Uploaded judgment for case {case.case_id}',
                    case,
                    request
                )
                
                # Notify participants
                notify_case_participants(
                    case,
                    'Judgment Uploaded',
                    f'Judgment has been uploaded for case {case.case_id}',
                    'judgment_uploaded'
                )
                
                messages.success(request, 'Judgment uploaded successfully! Case is now closed.')
                return redirect('case_detail', case_id=case_id)
            except Exception as e:
                messages.error(request, f'Error uploading judgment: {str(e)}')
    else:
        form = JudgmentForm()
    
    context = {
        'title': f'Upload Judgment - Case {case_id}',
        'user': user,
        'case': case,
        'form': form
    }
    return render(request, 'cases/upload_judgment.html', context)


@login_required
def update_case_status(request, case_id):
    """Update case status"""
    user = get_current_user(request)
    
    # Check permission
    if user.role not in ['admin', 'clerk', 'judge']:
        messages.error(request, 'You do not have permission to update case status.')
        return redirect('case_detail', case_id=case_id)
    
    try:
        case = Case.objects.get(case_id=case_id)
    except Case.DoesNotExist:
        messages.error(request, 'Case not found.')
        return redirect('case_list')
    
    if request.method == 'POST':
        # Check if it's an AJAX request
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            # Handle AJAX request from quick status modal
            new_status = request.POST.get('status')
            remarks = request.POST.get('remarks', '')
            
            if not new_status:
                return JsonResponse({'success': False, 'message': 'Status is required'})
                
            old_status = case.status
            case.status = new_status
            case.save()
            
            # Add comment if remarks provided
            if remarks:
                case.add_comment(user.username, f'Status changed from {old_status} to {new_status}. {remarks}')
            
            # Log activity
            log_activity(
                user.username,
                'status_updated',
                f'Changed status of case {case.case_id} from {old_status} to {new_status}',
                case,
                request
            )
            
            # Notify participants
            notify_case_participants(
                case,
                'Case Status Updated',
                f'Case {case.case_id} status has been updated to {new_status}',
                'status_updated'
            )
            
            return JsonResponse({'success': True, 'message': 'Status updated successfully'})
        
        else:
            # Handle regular form submission
            form = CaseStatusUpdateForm(request.POST)
            if form.is_valid():
                new_status = form.cleaned_data['status']
                remarks = form.cleaned_data.get('remarks', '')
                
                old_status = case.status
                case.status = new_status
                case.save()
                
                # Add comment if remarks provided
                if remarks:
                    case.add_comment(user.username, f'Status changed from {old_status} to {new_status}. {remarks}')
                
                # Log activity
                log_activity(
                    user.username,
                    'status_updated',
                    f'Changed status of case {case.case_id} from {old_status} to {new_status}',
                    case,
                    request
                )
                
                # Notify participants
                notify_case_participants(
                    case,
                    'Case Status Updated',
                    f'Case {case.case_id} status has been updated to {new_status}',
                    'status_updated'
                )
                
                messages.success(request, 'Case status updated successfully!')
                return redirect('case_detail', case_id=case_id)
    else:
        form = CaseStatusUpdateForm(initial={'status': case.status})
    
    context = {
        'title': f'Update Status - Case {case_id}',
        'user': user,
        'case': case,
        'form': form
    }
    return render(request, 'cases/update_status.html', context)


# ==================== Reports & Analytics Views ====================

@judge_required
def judge_performance_report(request):
    """Generate performance report for judge"""
    user = get_current_user(request)
    
    # Get all cases assigned to this judge
    assigned_cases = Case.objects(assigned_judge=user)
    
    # Calculate statistics
    total_cases = assigned_cases.count()
    closed_cases = assigned_cases.filter(status='closed').count()
    pending_cases = assigned_cases.filter(status__in=['filed', 'under_review', 'assigned', 'hearing_scheduled', 'in_progress']).count()
    judgment_pending = assigned_cases.filter(status='judgment_pending').count()
    
    # Monthly case completion stats
    now = datetime.utcnow()
    monthly_stats = []
    for i in range(6):  # Last 6 months
        month_start = now.replace(day=1) - timedelta(days=30*i)
        month_end = month_start.replace(day=28) + timedelta(days=4)
        month_end = month_end - timedelta(days=month_end.day)
        
        month_closed = assigned_cases.filter(
            status='closed',
            last_updated__gte=month_start,
            last_updated__lte=month_end
        ).count()
        
        monthly_stats.append({
            'month': month_start.strftime('%B %Y'),
            'closed_cases': month_closed
        })
    
    # Case type distribution
    case_types = {}
    for case in assigned_cases:
        case_type = case.case_type
        case_types[case_type] = case_types.get(case_type, 0) + 1
    
    # Average case resolution time
    avg_resolution_days = 0
    closed_with_dates = assigned_cases.filter(status='closed', last_updated__exists=True)
    if closed_with_dates.count() > 0:
        total_days = sum([
            (case.last_updated - case.filed_date).days 
            for case in closed_with_dates 
            if case.filed_date and case.last_updated
        ])
        avg_resolution_days = total_days // closed_with_dates.count()
    
    context = {
        'title': 'Judge Performance Report',
        'user': user,
        'total_cases': total_cases,
        'closed_cases': closed_cases,
        'pending_cases': pending_cases,
        'judgment_pending': judgment_pending,
        'completion_rate': round((closed_cases / total_cases * 100) if total_cases > 0 else 0, 1),
        'monthly_stats': list(reversed(monthly_stats)),
        'case_types': case_types,
        'avg_resolution_days': avg_resolution_days,
        'recent_closed_cases': assigned_cases.filter(status='closed').order_by('-last_updated')[:10]
    }
    return render(request, 'reports/judge_performance.html', context)


@judge_required
def judge_analytics(request):
    """Analytics dashboard for judge"""
    user = get_current_user(request)
    
    # Get all cases assigned to this judge
    assigned_cases = Case.objects(assigned_judge=user)
    
    # Workload analytics
    now = datetime.utcnow()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = today_start - timedelta(days=7)
    month_start = today_start - timedelta(days=30)
    
    analytics_data = {
        'cases_today': assigned_cases.filter(last_updated__gte=today_start).count(),
        'cases_this_week': assigned_cases.filter(last_updated__gte=week_start).count(),
        'cases_this_month': assigned_cases.filter(last_updated__gte=month_start).count(),
    }
    
    # Status distribution
    status_distribution = {}
    for case in assigned_cases:
        status = case.status
        status_distribution[status] = status_distribution.get(status, 0) + 1
    
    # Priority distribution
    priority_distribution = {}
    for case in assigned_cases:
        priority = case.priority
        priority_distribution[priority] = priority_distribution.get(priority, 0) + 1
    
    # Hearing schedule analytics
    upcoming_hearings = []
    for case in assigned_cases:
        next_hearing = case.get_next_hearing()
        if next_hearing:
            days_until = (next_hearing.date - now).days
            upcoming_hearings.append({
                'case': case,
                'hearing': next_hearing,
                'days_until': days_until
            })
    
    # Sort by closest hearing first
    upcoming_hearings.sort(key=lambda x: x['days_until'])
    
    # Recent activity
    recent_activities = ActivityLog.objects(
        user=user.username
    ).order_by('-timestamp')[:20]
    
    context = {
        'title': 'Judge Analytics',
        'user': user,
        'analytics_data': analytics_data,
        'status_distribution': status_distribution,
        'priority_distribution': priority_distribution,
        'upcoming_hearings': upcoming_hearings[:10],
        'recent_activities': recent_activities,
        'total_assigned': assigned_cases.count(),
        'active_cases': assigned_cases.filter(status__in=['hearing_scheduled', 'in_progress']).count(),
    }
    return render(request, 'reports/judge_analytics.html', context)
