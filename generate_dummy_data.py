#!/usr/bin/env python
"""
Generate realistic legal case management data for MongoDB
This creates authentic-looking cases, hearings, documents, and notifications
"""
import os
import django
import random
from datetime import datetime, timedelta
from faker import Faker

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'portal_project.settings')
django.setup()

from case_management.models import User, Case, Hearing, Document, Notification, ActivityLog

# Initialize Faker with proper locale
fake = Faker('en_IN')  # Indian locale for realistic Indian legal data

print("🏛️ Generating Realistic Legal Case Management Data")
print("=" * 60)

def clear_existing_data():
    """Clear existing data except users"""
    print("🧹 Clearing existing case data...")
    try:
        Case.objects.delete()
        Hearing.objects.delete() 
        Document.objects.delete()
        Notification.objects.delete()
        ActivityLog.objects.delete()
        print("✅ Cleared existing data")
    except Exception as e:
        print(f"⚠️  Some collections might not exist yet: {e}")
        print("✅ Continuing with data generation...")

def create_realistic_cases():
    """Create realistic legal cases"""
    
    # Get existing users
    users = list(User.objects.all())
    if not users:
        print("❌ No users found. Please run check_users.py first")
        return
    
    lawyers = [u for u in users if u.role == 'lawyer']
    judges = [u for u in users if u.role == 'judge'] 
    litigants = [u for u in users if u.role == 'litigant']
    
    print(f"👥 Found {len(lawyers)} lawyers, {len(judges)} judges, {len(litigants)} litigants")
    
    # Real case types and typical legal disputes
    case_types = [
        ('civil', 'Property Dispute'),
        ('civil', 'Contract Breach'),
        ('civil', 'Personal Injury'),
        ('civil', 'Family Dispute'),
        ('criminal', 'Theft Case'),
        ('criminal', 'Fraud Investigation'),
        ('civil', 'Employment Dispute'),
        ('civil', 'Landlord-Tenant Issue'),
        ('civil', 'Insurance Claim'),
        ('civil', 'Business Partnership Dispute'),
        ('criminal', 'Traffic Violation'),
        ('civil', 'Defamation Case'),
        ('civil', 'Intellectual Property'),
        ('civil', 'Medical Negligence'),
        ('civil', 'Construction Dispute')
    ]
    
    # Real Indian company names and person names
    real_parties = [
        "Sharma Construction Pvt Ltd",
        "Mumbai Real Estate Co",
        "Delhi Transport Services", 
        "Bangalore IT Solutions",
        "Chennai Manufacturing Ltd",
        "Kolkata Trading Company",
        "Ahmedabad Textiles",
        "Pune Software Systems",
        "Hyderabad Pharmaceuticals",
        "Jaipur Handicrafts Export",
        "Rajesh Kumar",
        "Priya Sharma", 
        "Amit Patel",
        "Sunita Gupta",
        "Rahul Singh",
        "Kavya Reddy",
        "Vikram Agarwal",
        "Meera Joshi",
        "Arjun Malhotra",
        "Deepika Rao"
    ]
    
    statuses = ['filed', 'under_review', 'hearing_scheduled', 'in_progress', 'judgment_pending', 'closed']
    
    cases_created = 0
    
    for i in range(25):  # Create 25 realistic cases
        case_type, case_category = random.choice(case_types)
        
        # Generate realistic case details
        plaintiff = random.choice(real_parties)
        defendant = random.choice([p for p in real_parties if p != plaintiff])
        
        # Create realistic case titles and descriptions
        if case_category == 'Property Dispute':
            title = f"{plaintiff} vs {defendant} - Property Rights"
            description = f"Dispute regarding ownership and possession of property located in {fake.city()}. The plaintiff claims rightful ownership while defendant contests the claim based on prior agreements."
            
        elif case_category == 'Contract Breach':
            title = f"{plaintiff} vs {defendant} - Breach of Contract"
            description = f"Allegations of contract violation regarding supply agreement dated {fake.date_between(start_date='-2y')}. Plaintiff seeks damages for non-performance and breach of terms."
            
        elif case_category == 'Personal Injury':
            title = f"{plaintiff} vs {defendant} - Personal Injury Claim"
            description = f"Compensation sought for injuries sustained in accident on {fake.date_between(start_date='-1y')}. Medical expenses and loss of income claimed."
            
        elif case_category == 'Employment Dispute':
            title = f"{plaintiff} vs {defendant} - Wrongful Termination" 
            description = f"Former employee alleges wrongful termination without proper notice. Seeking compensation for illegal dismissal and unpaid dues."
            
        elif case_category == 'Theft Case':
            title = f"State vs {defendant} - Theft Charges"
            description = f"Criminal charges filed for theft of property worth ₹{random.randint(10000, 500000)}. Investigation ongoing with evidence collection."
            plaintiff = "State of Maharashtra" if random.choice([True, False]) else "State of Delhi"
            
        else:
            title = f"{plaintiff} vs {defendant} - {case_category}"
            description = f"Legal dispute involving {case_category.lower()}. Details of the case include various allegations and counter-claims between parties."
        
        # Realistic filing dates (last 2 years)
        filed_date = fake.date_time_between(start_date='-2y', end_date='now')
        
        # Create case
        case = Case(
            title=title,
            description=description,
            case_type=case_type,
            status=random.choice(statuses),
            plaintiff=plaintiff,
            defendant=defendant,
            filed_by=random.choice(lawyers).username if lawyers else 'lawyer1',
            filed_date=filed_date,
            assigned_judge=random.choice(judges).username if judges else None,
            priority=random.choice(['low', 'medium', 'high']),
            estimated_amount=random.randint(50000, 10000000) if case_type == 'civil' else None
        )
        
        # Add realistic case facts
        case.case_facts = [
            f"Incident occurred on {fake.date_between(start_date='-2y')}",
            f"Location: {fake.address()}",
            f"Parties were in {random.choice(['business', 'personal', 'professional'])} relationship",
            f"Initial agreement dated {fake.date_between(start_date='-3y', end_date='-1y')}",
            f"Dispute arose regarding {random.choice(['payment', 'performance', 'delivery', 'quality', 'timeline'])}"
        ]
        
        # Add timeline events
        timeline_events = []
        current_date = filed_date
        
        for event_num in range(random.randint(2, 6)):
            current_date += timedelta(days=random.randint(15, 45))
            if current_date > datetime.now():
                break
                
            events = [
                "Case documents submitted",
                "Response filed by defendant", 
                "Evidence collection completed",
                "Witness statements recorded",
                "Court hearing scheduled",
                "Mediation session conducted",
                "Additional documents requested",
                "Expert opinion submitted",
                "Settlement discussions initiated"
            ]
            
            timeline_events.append({
                'date': current_date,
                'event': random.choice(events),
                'description': f"Updated by {random.choice(['clerk', 'lawyer', 'judge'])}"
            })
        
        case.timeline = timeline_events
        case.save()
        cases_created += 1
        
        if cases_created % 5 == 0:
            print(f"✅ Created {cases_created} cases...")
    
    print(f"🎯 Successfully created {cases_created} realistic cases")
    return Case.objects.all()

def create_hearings_for_cases(cases):
    """Create realistic hearings for cases"""
    
    print("⚖️ Creating hearing schedules...")
    
    hearing_types = [
        'preliminary_hearing',
        'evidence_hearing', 
        'arguments_hearing',
        'final_hearing',
        'mediation',
        'case_management'
    ]
    
    hearing_statuses = ['scheduled', 'completed', 'postponed', 'in_progress']
    
    hearings_created = 0
    
    for case in cases:
        # Create 1-3 hearings per case
        num_hearings = random.randint(1, 3)
        
        for i in range(num_hearings):
            # Schedule hearings in the future or recent past
            if i == 0:
                # First hearing usually soon after filing
                hearing_date = case.filed_date + timedelta(days=random.randint(30, 90))
            else:
                # Subsequent hearings
                hearing_date = case.filed_date + timedelta(days=random.randint(60, 200))
            
            # Court rooms and realistic locations
            courtrooms = [
                "Courtroom 1, District Court Delhi",
                "Courtroom 3, High Court Mumbai", 
                "Courtroom 2, Sessions Court Bangalore",
                "Courtroom 5, District Court Chennai",
                "Courtroom 1, High Court Kolkata"
            ]
            
            hearing = Hearing(
                case_id=case.case_number,
                hearing_date=hearing_date,
                hearing_type=random.choice(hearing_types),
                location=random.choice(courtrooms),
                status=random.choice(hearing_statuses),
                judge=case.assigned_judge,
                purpose=f"To hear arguments and examine evidence in case {case.case_number}"
            )
            
            # Add notes if hearing is completed
            if hearing.status == 'completed':
                notes = [
                    "All parties present. Arguments heard.",
                    "Documents submitted and accepted.",
                    "Witness examination completed.",
                    "Further evidence requested.", 
                    "Next hearing date fixed.",
                    "Settlement terms discussed."
                ]
                hearing.notes = random.choice(notes)
            
            hearing.save()
            hearings_created += 1
    
    print(f"✅ Created {hearings_created} hearing schedules")

def create_case_documents(cases):
    """Create realistic case documents"""
    
    print("📄 Creating case documents...")
    
    document_types = [
        'petition',
        'evidence', 
        'witness_statement',
        'expert_opinion',
        'legal_notice',
        'court_order',
        'settlement_deed',
        'appeal',
        'affidavit'
    ]
    
    # Realistic document names
    doc_names = {
        'petition': ['Original Petition', 'Amended Petition', 'Supplementary Petition'],
        'evidence': ['Property Documents', 'Financial Records', 'Email Communications', 'CCTV Footage', 'Medical Reports'],
        'witness_statement': ['Witness Statement - John Doe', 'Expert Witness Report', 'Character Witness Statement'], 
        'expert_opinion': ['Technical Expert Report', 'Medical Expert Opinion', 'Financial Analysis Report'],
        'legal_notice': ['Legal Notice to Defendant', 'Demand Notice', 'Cease and Desist Notice'],
        'court_order': ['Interim Order', 'Stay Order', 'Final Judgment', 'Direction Order'],
        'settlement_deed': ['Mutual Settlement Agreement', 'Mediation Settlement', 'Out of Court Settlement'],
        'appeal': ['Appeal Petition', 'Review Petition', 'Revision Application'],
        'affidavit': ['Affidavit of Service', 'Financial Affidavit', 'Witness Affidavit']
    }
    
    docs_created = 0
    users = list(User.objects.all())
    
    for case in cases:
        # Create 2-5 documents per case
        num_docs = random.randint(2, 5)
        
        for i in range(num_docs):
            doc_type = random.choice(document_types)
            doc_title = random.choice(doc_names[doc_type])
            
            # Realistic file paths 
            extensions = ['pdf', 'docx', 'jpg', 'png']
            file_path = f"documents/{case.case_number}/{doc_title.lower().replace(' ', '_')}.{random.choice(extensions)}"
            
            document = Document(
                case_id=case.case_number,
                title=doc_title,
                document_type=doc_type,
                file_path=file_path,
                uploaded_by=random.choice(users).username,
                upload_date=fake.date_time_between(start_date=case.filed_date, end_date='now'),
                file_size=random.randint(100, 10000),  # KB
                description=f"{doc_title} related to case {case.case_number}"
            )
            
            document.save()
            docs_created += 1
    
    print(f"✅ Created {docs_created} case documents")

def create_notifications(users):
    """Create realistic notifications"""
    
    print("🔔 Creating notifications...")
    
    notification_types = [
        "Case filed successfully",
        "Hearing scheduled for {date}",
        "Document uploaded: {doc}",
        "Case status updated to {status}",
        "New comment added to your case", 
        "Judgment pronounced in case {case}",
        "Payment due for case filing fees",
        "Expert opinion submitted",
        "Settlement proposal received",
        "Appeal deadline approaching"
    ]
    
    notifs_created = 0
    cases = list(Case.objects.all())
    
    for user in users:
        # Create 3-8 notifications per user
        num_notifs = random.randint(3, 8)
        
        for i in range(num_notifs):
            case = random.choice(cases)
            
            # Pick notification template and customize
            notif_template = random.choice(notification_types)
            
            if "{date}" in notif_template:
                future_date = fake.date_between(start_date='today', end_date='+30d')
                title = notif_template.format(date=future_date.strftime('%B %d, %Y'))
            elif "{doc}" in notif_template:
                docs = ['Evidence File', 'Witness Statement', 'Expert Report', 'Legal Notice']
                title = notif_template.format(doc=random.choice(docs))
            elif "{status}" in notif_template:
                statuses = ['Under Review', 'Hearing Scheduled', 'In Progress'] 
                title = notif_template.format(status=random.choice(statuses))
            elif "{case}" in notif_template:
                title = notif_template.format(case=case.case_number)
            else:
                title = notif_template
            
            # Create realistic notification message
            messages = [
                f"Your case {case.case_number} has been updated. Please check the latest status.",
                f"Important: Action required for case {case.case_number}. Review the attached documents.",
                f"Reminder: Court hearing scheduled for case {case.case_number}. Please be present.",
                f"Good news! Settlement discussions have started for case {case.case_number}.",
                f"Document verification completed for case {case.case_number}. Proceeding to next stage."
            ]
            
            notification = Notification(
                recipient=user.username,
                title=title,
                message=random.choice(messages),
                notification_type=random.choice(['info', 'success', 'warning']),
                is_read=random.choice([True, False]),
                created_date=fake.date_time_between(start_date='-30d', end_date='now'),
                related_case_id=case.case_number
            )
            
            notification.save()
            notifs_created += 1
    
    print(f"✅ Created {notifs_created} notifications")

def create_activity_logs():
    """Create realistic activity logs"""
    
    print("📊 Creating activity logs...")
    
    users = list(User.objects.all())
    cases = list(Case.objects.all())
    
    actions = [
        'login', 'logout', 'file_case', 'upload_document', 'schedule_hearing',
        'update_case_status', 'add_comment', 'assign_judge', 'create_user',
        'view_case_details', 'download_document', 'send_notification'
    ]
    
    logs_created = 0
    
    for i in range(100):  # Create 100 activity logs
        user = random.choice(users)
        action = random.choice(actions)
        
        # Create realistic descriptions
        descriptions = {
            'login': f"User logged in from {fake.ipv4()}",
            'file_case': f"New case filed: {random.choice(cases).case_number}",
            'upload_document': f"Document uploaded for case {random.choice(cases).case_number}",
            'schedule_hearing': f"Hearing scheduled for {fake.date_between(start_date='today', end_date='+60d')}",
            'update_case_status': f"Case status updated for {random.choice(cases).case_number}",
            'view_case_details': f"Viewed case details: {random.choice(cases).case_number}",
        }
        
        description = descriptions.get(action, f"User performed {action}")
        
        activity_log = ActivityLog(
            user=user.username,
            action=action,
            description=description,
            timestamp=fake.date_time_between(start_date='-60d', end_date='now'),
            ip_address=fake.ipv4()
        )
        
        activity_log.save()
        logs_created += 1
    
    print(f"✅ Created {logs_created} activity logs")

def main():
    """Main function to generate all dummy data"""
    try:
        # Clear existing data
        clear_existing_data()
        
        # Create realistic data
        cases = create_realistic_cases()
        create_hearings_for_cases(cases)
        create_case_documents(cases)
        
        users = list(User.objects.all())
        create_notifications(users)
        create_activity_logs()
        
        print("\n🎉 DUMMY DATA GENERATION COMPLETE!")
        print("=" * 50)
        print(f"📊 Summary:")
        print(f"   Cases: {Case.objects.count()}")
        print(f"   Hearings: {Hearing.objects.count()}")
        print(f"   Documents: {Document.objects.count()}")
        print(f"   Notifications: {Notification.objects.count()}")
        print(f"   Activity Logs: {ActivityLog.objects.count()}")
        print(f"   Users: {User.objects.count()}")
        
        print(f"\n🚀 Ready to test!")
        print(f"   Login with: admin / admin123")
        print(f"   URL: http://127.0.0.1:8000/")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()