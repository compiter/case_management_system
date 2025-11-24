"""
URL Configuration for case_management app
"""
from django.urls import path
from . import views
from .views_extended import (
    case_detail, upload_document, download_document,
    schedule_hearing, add_comment, assign_judge,
    upload_judgment, update_case_status, judge_performance_report, judge_analytics
)
from .views_admin import (
    notifications, mark_notification_read, unread_notifications_count,
    profile, edit_profile, change_password,
    user_management, verify_user, analytics, activity_logs, search,
    add_judge, suspend_user, activate_user, clear_old_logs
)

urlpatterns = [
    # Home & Auth
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('pending-verification/', views.pending_verification, name='pending_verification'),
    
    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Case Management
    path('cases/', views.case_list, name='case_list'),
    path('cases/file/', views.file_case, name='file_case'),
    path('cases/<str:case_id>/', case_detail, name='case_detail'),
    path('cases/<str:case_id>/upload-document/', upload_document, name='upload_document'),
    path('cases/<str:case_id>/documents/<str:document_id>/download/', download_document, name='download_document'),
    path('cases/<str:case_id>/schedule-hearing/', schedule_hearing, name='schedule_hearing'),
    path('cases/<str:case_id>/add-comment/', add_comment, name='add_comment'),
    path('cases/<str:case_id>/assign-judge/', assign_judge, name='assign_judge'),
    path('cases/<str:case_id>/upload-judgment/', upload_judgment, name='upload_judgment'),
    path('cases/<str:case_id>/update-status/', update_case_status, name='update_case_status'),
    
    # Notifications
    path('notifications/', notifications, name='notifications'),
    path('notifications/<str:notification_id>/read/', mark_notification_read, name='mark_notification_read'),
    path('api/notifications/unread-count/', unread_notifications_count, name='unread_notifications_count'),
    
    # Profile
    path('profile/', profile, name='profile'),
    path('profile/edit/', edit_profile, name='edit_profile'),
    path('profile/change-password/', change_password, name='change_password'),
    
    # Admin
    path('admin/users/', user_management, name='user_management'),
    path('admin/users/<str:user_id>/verify/', verify_user, name='verify_user'),
    path('admin/users/add-judge/', add_judge, name='add_judge'),
    path('admin/users/<str:user_id>/suspend/', suspend_user, name='suspend_user'),
    path('admin/users/<str:user_id>/activate/', activate_user, name='activate_user'),
    path('admin/analytics/', analytics, name='analytics'),
    path('admin/logs/', activity_logs, name='activity_logs'),
    path('admin/logs/clear-old/', clear_old_logs, name='clear_old_logs'),
    
    # Search
    path('search/', search, name='search'),
    
    # Reports & Analytics
    path('reports/judge-performance/', judge_performance_report, name='judge_performance_report'),
    path('judge-analytics/', judge_analytics, name='judge_analytics'),
]
