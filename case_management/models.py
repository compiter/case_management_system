"""
MongoDB Models for Case Management System
Using mongoengine ODM for Django integration
"""
from mongoengine import (
    Document, EmbeddedDocument, 
    StringField, EmailField, BooleanField, DateTimeField,
    ReferenceField, ListField, EmbeddedDocumentField,
    EmbeddedDocumentListField, IntField, FileField
)
from django.contrib.auth.hashers import make_password, check_password
from datetime import datetime
import uuid


# ==================== User Model ====================
class User(Document):
    """User model with role-based access"""
    ROLE_CHOICES = (
        ('admin', 'Administrator'),
        ('judge', 'Judge'),
        ('lawyer', 'Lawyer'),
        ('litigant', 'Litigant'),
        ('clerk', 'Clerk'),
    )
    
    user_id = StringField(required=True, unique=True, default=lambda: str(uuid.uuid4()))
    username = StringField(required=True, unique=True, max_length=150)
    email = EmailField(required=True, unique=True)
    password = StringField(required=True)
    
    # Profile Information
    first_name = StringField(max_length=100)
    last_name = StringField(max_length=100)
    phone = StringField(max_length=15)
    address = StringField()
    
    # Role & Status
    role = StringField(required=True, choices=ROLE_CHOICES, default='litigant')
    is_active = BooleanField(default=True)
    is_verified = BooleanField(default=False)
    
    # Timestamps
    date_joined = DateTimeField(default=datetime.utcnow)
    last_login = DateTimeField()
    
    meta = {
        'collection': 'users',
        'indexes': [
            'username',
            'email',
            'role',
            'user_id'
        ]
    }
    
    def set_password(self, raw_password):
        """Hash and set the user's password"""
        self.password = make_password(raw_password)
    
    def check_password(self, raw_password):
        """Check if the provided password matches the stored hash"""
        return check_password(raw_password, self.password)
    
    def get_full_name(self):
        """Return full name of the user"""
        return f"{self.first_name} {self.last_name}".strip()
    
    def __str__(self):
        return f"{self.username} ({self.role})"


# ==================== Embedded Documents ====================
class Hearing(EmbeddedDocument):
    """Embedded document for hearing information"""
    hearing_id = StringField(default=lambda: str(uuid.uuid4()))
    date = DateTimeField(required=True)
    location = StringField(default="Court Room 1")
    remarks = StringField()
    status = StringField(choices=[
        ('scheduled', 'Scheduled'),
        ('completed', 'Completed'),
        ('postponed', 'Postponed'),
        ('cancelled', 'Cancelled')
    ], default='scheduled')
    created_by = StringField()
    created_at = DateTimeField(default=datetime.utcnow)


class DocumentFile(EmbeddedDocument):
    """Embedded document for file uploads"""
    document_id = StringField(default=lambda: str(uuid.uuid4()))
    file_name = StringField(required=True)
    file_path = StringField(required=True)
    file_type = StringField()  # pdf, jpg, png, docx
    file_size = IntField()  # in bytes
    description = StringField()
    uploaded_by = StringField(required=True)  # username
    uploaded_at = DateTimeField(default=datetime.utcnow)
    
    def __str__(self):
        return self.file_name


class Comment(EmbeddedDocument):
    """Embedded document for case comments"""
    comment_id = StringField(default=lambda: str(uuid.uuid4()))
    user = StringField(required=True)  # username
    comment_text = StringField(required=True)
    timestamp = DateTimeField(default=datetime.utcnow)
    
    def __str__(self):
        return f"Comment by {self.user}"


# ==================== Case Model ====================
class Case(Document):
    """Main case document"""
    CASE_TYPE_CHOICES = (
        ('civil', 'Civil'),
        ('criminal', 'Criminal'),
        ('family', 'Family'),
        ('corporate', 'Corporate'),
        ('property', 'Property'),
        ('other', 'Other'),
    )
    
    STATUS_CHOICES = (
        ('filed', 'Filed'),
        ('under_review', 'Under Review'),
        ('approved', 'Approved'),
        ('assigned', 'Assigned'),
        ('hearing_scheduled', 'Hearing Scheduled'),
        ('in_progress', 'In Progress'),
        ('judgment_pending', 'Judgment Pending'),
        ('closed', 'Closed'),
        ('dismissed', 'Dismissed'),
    )
    
    case_id = StringField(required=True, unique=True, default=lambda: f"CASE{uuid.uuid4().hex[:8].upper()}")
    
    # Case Details
    title = StringField(required=True, max_length=500)
    description = StringField(required=True)
    case_type = StringField(required=True, choices=CASE_TYPE_CHOICES)
    case_number = StringField()  # Court-assigned case number
    
    # Parties Involved
    filed_by = ReferenceField(User, required=True)  # Lawyer who filed
    plaintiff = StringField(required=True)
    defendant = StringField(required=True)
    litigants = ListField(StringField())  # Usernames of litigants involved
    
    # Assignment
    assigned_judge = ReferenceField(User)
    verified_by = StringField()  # Clerk who verified
    
    # Status & Priority
    status = StringField(choices=STATUS_CHOICES, default='filed')
    priority = StringField(choices=[
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent')
    ], default='medium')
    
    # Hearings & Documents
    hearing_history = EmbeddedDocumentListField(Hearing)
    documents = EmbeddedDocumentListField(DocumentFile)
    comments = EmbeddedDocumentListField(Comment)
    
    # Judgment
    judgment = StringField()
    judgment_date = DateTimeField()
    judgment_file = StringField()  # Path to judgment document
    
    # Timestamps
    filed_date = DateTimeField(default=datetime.utcnow)
    last_updated = DateTimeField(default=datetime.utcnow)
    closed_date = DateTimeField()
    
    meta = {
        'collection': 'cases',
        'indexes': [
            'case_id',
            'status',
            'case_type',
            'filed_by',
            'assigned_judge',
            '-filed_date',  # Descending order
        ]
    }
    
    def add_hearing(self, date, location, remarks, created_by):
        """Add a new hearing to the case"""
        hearing = Hearing(
            date=date,
            location=location,
            remarks=remarks,
            created_by=created_by
        )
        self.hearing_history.append(hearing)
        self.last_updated = datetime.utcnow()
        self.save()
    
    def add_document(self, file_name, file_path, file_type, file_size, uploaded_by, description=''):
        """Add a new document to the case"""
        doc = DocumentFile(
            file_name=file_name,
            file_path=file_path,
            file_type=file_type,
            file_size=file_size,
            description=description,
            uploaded_by=uploaded_by
        )
        self.documents.append(doc)
        self.last_updated = datetime.utcnow()
        self.save()
    
    def add_comment(self, user, comment_text):
        """Add a comment to the case"""
        comment = Comment(
            user=user,
            comment_text=comment_text
        )
        self.comments.append(comment)
        self.last_updated = datetime.utcnow()
        self.save()
    
    def get_next_hearing(self):
        """Get the next scheduled hearing"""
        now = datetime.utcnow()
        upcoming = [h for h in self.hearing_history if h.date > now and h.status == 'scheduled']
        return sorted(upcoming, key=lambda x: x.date)[0] if upcoming else None
    
    def __str__(self):
        return f"{self.case_id}: {self.title}"


# ==================== Notification Model ====================
class Notification(Document):
    """Notification model for user alerts"""
    notification_id = StringField(default=lambda: str(uuid.uuid4()))
    user = ReferenceField(User, required=True)
    
    # Notification Content
    title = StringField(required=True, max_length=200)
    message = StringField(required=True)
    notification_type = StringField(choices=[
        ('case_filed', 'Case Filed'),
        ('case_assigned', 'Case Assigned'),
        ('hearing_scheduled', 'Hearing Scheduled'),
        ('document_uploaded', 'Document Uploaded'),
        ('comment_added', 'Comment Added'),
        ('judgment_uploaded', 'Judgment Uploaded'),
        ('status_updated', 'Status Updated'),
        ('general', 'General')
    ], default='general')
    
    # Related Case
    case = ReferenceField(Case)
    
    # Status
    is_read = BooleanField(default=False)
    is_emailed = BooleanField(default=False)
    
    # Timestamps
    created_at = DateTimeField(default=datetime.utcnow)
    read_at = DateTimeField()
    
    meta = {
        'collection': 'notifications',
        'indexes': [
            'user',
            'is_read',
            '-created_at',
        ]
    }
    
    def mark_as_read(self):
        """Mark notification as read"""
        self.is_read = True
        self.read_at = datetime.utcnow()
        self.save()
    
    def __str__(self):
        return f"{self.title} - {self.user.username}"


# ==================== Activity Log Model ====================
class ActivityLog(Document):
    """Log all important activities in the system"""
    log_id = StringField(default=lambda: str(uuid.uuid4()))
    
    # Activity Details
    user = StringField(required=True)  # username
    action = StringField(required=True)  # "created_case", "uploaded_document", etc.
    description = StringField(required=True)
    
    # Related Objects
    case = ReferenceField(Case)
    
    # Metadata
    ip_address = StringField()
    user_agent = StringField()
    
    # Timestamp
    timestamp = DateTimeField(default=datetime.utcnow)
    
    meta = {
        'collection': 'activity_logs',
        'indexes': [
            'user',
            'action',
            '-timestamp',
            'case'
        ]
    }
    
    def __str__(self):
        return f"{self.user} - {self.action} at {self.timestamp}"
