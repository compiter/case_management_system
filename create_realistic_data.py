#!/usr/bin/env python
"""
Generate realistic legal case management data for MongoDB
Simplified version that matches the actual model structure
"""
import os
import django
import random
from datetime import datetime, timedelta

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'portal_project.settings')
django.setup()

from case_management.models import User, Case, Notification, ActivityLog

print("🏛️ Generating Realistic Legal Case Management Data")
print("=" * 60)

def create_realistic_cases():
    """Create realistic legal cases"""
    
    # Get existing users
    users = list(User.objects.all())
    if not users:
        print("❌ No users found. Please run check_users.py first")
        return []
    
    lawyers = [u for u in users if u.role == 'lawyer']
    judges = [u for u in users if u.role == 'judge'] 
    litigants = [u for u in users if u.role == 'litigant']
    
    print(f"👥 Found {len(lawyers)} lawyers, {len(judges)} judges, {len(litigants)} litigants")
    
    # Real case types and typical legal disputes
    case_scenarios = [
        {
            'type': 'civil',
            'title': 'Property Ownership Dispute - Sharma vs Patel',
            'plaintiff': 'Rajesh Sharma',
            'defendant': 'Amit Patel', 
            'description': 'Dispute regarding ownership rights of commercial property in Mumbai. Plaintiff claims rightful ownership based on registered sale deed while defendant contests based on prior possession and improvements made to the property.'
        },
        {
            'type': 'civil',
            'title': 'Contract Breach - TechSoft Solutions vs GlobalCorp',
            'plaintiff': 'TechSoft Solutions Pvt Ltd',
            'defendant': 'GlobalCorp Industries',
            'description': 'Software development contract worth ₹25 lakhs allegedly breached. Plaintiff seeks compensation for incomplete payments and additional work requested beyond scope. Defendant claims non-delivery of agreed specifications.'
        },
        {
            'type': 'criminal', 
            'title': 'Fraud Investigation - State vs Kumar',
            'plaintiff': 'State of Maharashtra',
            'defendant': 'Vikram Kumar',
            'description': 'Financial fraud case involving misappropriation of company funds worth ₹45 lakhs. Accused allegedly created false invoices and diverted payments to personal accounts over 18-month period.'
        },
        {
            'type': 'civil',
            'title': 'Employment Termination - Priya Gupta vs DataTech Corp',
            'plaintiff': 'Priya Gupta',
            'defendant': 'DataTech Corporation',
            'description': 'Wrongful termination case filed by senior manager. Plaintiff alleges termination without proper notice or cause, seeking compensation for lost wages and damages to reputation.'
        },
        {
            'type': 'family',
            'title': 'Property Settlement - Agarwal Family Dispute',
            'plaintiff': 'Sunita Agarwal',
            'defendant': 'Rohit Agarwal',
            'description': 'Family property dispute involving ancestral property worth ₹2 crores. Dispute arose over equal distribution among siblings after father\'s demise.'
        },
        {
            'type': 'civil',
            'title': 'Medical Negligence - Patients vs City Hospital',
            'plaintiff': 'Ravi Malhotra',
            'defendant': 'City Multi-Specialty Hospital',
            'description': 'Medical negligence case filed by patient\'s family. Alleges improper diagnosis and treatment leading to complications. Seeking compensation for medical expenses and mental trauma.'
        },
        {
            'type': 'property',
            'title': 'Landlord-Tenant Dispute - Shah vs Residency Complex',
            'plaintiff': 'Deepak Shah',
            'defendant': 'Green Valley Residency',
            'description': 'Commercial lease dispute over rent revision and maintenance charges. Tenant challenges arbitrary rent increase and seeks refund of excess security deposit.'
        },
        {
            'type': 'civil',
            'title': 'Insurance Claim Rejection - Mehta vs National Insurance',
            'plaintiff': 'Kavya Mehta',
            'defendant': 'National Insurance Company',
            'description': 'Vehicle insurance claim worth ₹3.5 lakhs rejected by insurance company. Plaintiff alleges wrongful denial despite valid policy and proper documentation.'
        },
        {
            'type': 'corporate',
            'title': 'Partnership Dissolution - InfoTech Partners Dispute',
            'plaintiff': 'Arjun Enterprises',
            'defendant': 'TechVision Solutions',
            'description': 'Business partnership dissolution case involving IT services company. Dispute over asset distribution and liability sharing after partnership breakdown.'
        },
        {
            'type': 'civil',
            'title': 'Construction Defect - Homeowners vs BuildPro Ltd',
            'plaintiff': 'Flat Owners Association',
            'defendant': 'BuildPro Construction Ltd',
            'description': 'Construction defect case filed by apartment owners. Alleges poor construction quality, water leakage, and structural defects. Seeking repair costs and compensation.'
        },
        {
            'type': 'criminal',
            'title': 'Cyber Crime - State vs Online Fraudsters',
            'plaintiff': 'State of Delhi',
            'defendant': 'Unknown Cyber Criminals',
            'description': 'Cyber crime investigation involving online fraud and identity theft. Multiple victims lost money through fake investment schemes promoted on social media.'
        },
        {
            'type': 'civil',
            'title': 'Intellectual Property Theft - CreativeStudio vs CopyDesigns',
            'plaintiff': 'CreativeStudio Pvt Ltd',
            'defendant': 'CopyDesigns Agency',
            'description': 'Copyright infringement case involving unauthorized use of creative designs. Plaintiff alleges systematic copying of proprietary design templates and client presentations.'
        },
        {
            'type': 'civil',
            'title': 'Defamation Case - Celebrity vs News Channel',
            'plaintiff': 'Bollywood Actor Rajesh Khanna',
            'defendant': 'Prime Time News Channel',
            'description': 'Defamation case filed over false news reports about personal life. Plaintiff seeks damages for harm caused to reputation and career due to unverified allegations.'
        },
        {
            'type': 'family',
            'title': 'Child Custody - Parents Custody Battle',
            'plaintiff': 'Neha Singh',
            'defendant': 'Rahul Singh',
            'description': 'Child custody case following divorce proceedings. Both parents seek custody of 8-year-old child. Court to determine best interests of child and visitation rights.'
        },
        {
            'type': 'civil',
            'title': 'Consumer Complaint - Buyers vs Real Estate Developer',
            'plaintiff': 'Flat Buyers Group',
            'defendant': 'DreamHome Developers',
            'description': 'Consumer protection case filed by home buyers for project delays and changed specifications. Developer failed to deliver possession within promised timeline.'
        }
    ]
    
    statuses = ['filed', 'under_review', 'approved', 'assigned', 'hearing_scheduled', 'in_progress', 'judgment_pending', 'closed']
    priorities = ['low', 'medium', 'high', 'urgent']
    
    cases_created = 0
    created_cases = []
    
    for i, scenario in enumerate(case_scenarios):
        # Realistic filing dates (last 18 months)
        filed_date = datetime.now() - timedelta(days=random.randint(30, 540))
        
        # Generate realistic case number
        case_number = f"CC/{filed_date.year}/{''.join([str(random.randint(0, 9)) for _ in range(4)])}"
        
        try:
            # Get a lawyer to file the case
            filing_lawyer = random.choice(lawyers) if lawyers else None
            if not filing_lawyer:
                print("⚠️  No lawyers found, skipping case creation")
                continue
            
            # Create case
            case = Case(
                title=scenario['title'],
                description=scenario['description'],
                case_type=scenario['type'],
                case_number=case_number,
                plaintiff=scenario['plaintiff'],
                defendant=scenario['defendant'],
                filed_by=filing_lawyer,
                status=random.choice(statuses),
                priority=random.choice(priorities),
                filed_date=filed_date
            )
            
            # Assign judge to some cases
            if random.choice([True, False]) and judges:
                case.assigned_judge = random.choice(judges)
            
            # Add some litigants
            if litigants and random.choice([True, False]):
                case.litigants = [random.choice(litigants).username]
            
            case.save()
            created_cases.append(case)
            cases_created += 1
            
            if cases_created % 3 == 0:
                print(f"✅ Created {cases_created} cases...")
                
        except Exception as e:
            print(f"⚠️  Error creating case {i+1}: {e}")
            continue
    
    print(f"🎯 Successfully created {cases_created} realistic cases")
    return created_cases

def create_notifications(users, cases):
    """Create realistic notifications"""
    
    print("🔔 Creating notifications...")
    
    notification_templates = [
        ("Case Update", "Your case {case} status has been updated to {status}"),
        ("Hearing Scheduled", "Court hearing scheduled for {case} on {date}"),
        ("Document Required", "Additional documents required for case {case}"),
        ("Assignment", "Case {case} has been assigned to Judge {judge}"),
        ("Payment Due", "Court fee payment pending for case {case}"),
        ("Judgment", "Judgment has been pronounced in case {case}"),
    ]
    
    notifs_created = 0
    
    for user in users:
        # Create 2-5 notifications per user
        num_notifs = random.randint(2, 5)
        
        for i in range(num_notifs):
            if not cases:
                continue
                
            case = random.choice(cases)
            title, message_template = random.choice(notification_templates)
            
            # Customize message
            if "{case}" in message_template:
                message = message_template.replace("{case}", case.case_number)
            if "{status}" in message:
                message = message.replace("{status}", case.status.replace('_', ' ').title())
            if "{date}" in message:
                future_date = datetime.now() + timedelta(days=random.randint(7, 30))
                message = message.replace("{date}", future_date.strftime('%B %d, %Y'))
            if "{judge}" in message and case.assigned_judge:
                message = message.replace("{judge}", case.assigned_judge.get_full_name())
            
            notification = Notification(
                user=user,
                title=title,
                message=message,
                notification_type='general',
                is_read=random.choice([True, False]),
                created_at=datetime.now() - timedelta(days=random.randint(0, 15)),
                case=case
            )
            
            try:
                notification.save()
                notifs_created += 1
            except Exception as e:
                print(f"⚠️  Error creating notification: {e}")
                continue
    
    print(f"✅ Created {notifs_created} notifications")

def create_activity_logs(users, cases):
    """Create realistic activity logs"""
    
    print("📊 Creating activity logs...")
    
    actions = [
        ('login', 'User logged in'),
        ('file_case', 'Filed new case'),
        ('view_case', 'Viewed case details'),
        ('update_case', 'Updated case information'),
        ('assign_judge', 'Assigned judge to case'),
        ('add_comment', 'Added comment to case'),
        ('upload_document', 'Uploaded case document'),
    ]
    
    logs_created = 0
    
    for i in range(50):  # Create 50 activity logs
        try:
            user = random.choice(users)
            action, base_description = random.choice(actions)
            
            # Customize description
            if action in ['file_case', 'view_case', 'update_case'] and cases:
                case = random.choice(cases)
                description = f"{base_description}: {case.case_number}"
            else:
                description = base_description
            
            activity_log = ActivityLog(
                user=user.username,
                action=action,
                description=description,
                timestamp=datetime.now() - timedelta(days=random.randint(0, 30)),
                ip_address=f"192.168.1.{random.randint(1, 254)}"
            )
            
            activity_log.save()
            logs_created += 1
            
        except Exception as e:
            print(f"⚠️  Error creating activity log: {e}")
            continue
    
    print(f"✅ Created {logs_created} activity logs")

def main():
    """Main function to generate all dummy data"""
    try:
        print("📋 Starting data generation...")
        
        # Create realistic data
        cases = create_realistic_cases()
        
        users = list(User.objects.all())
        if users:
            create_notifications(users, cases)
            create_activity_logs(users, cases)
        
        print("\n🎉 DUMMY DATA GENERATION COMPLETE!")
        print("=" * 50)
        print(f"📊 Summary:")
        print(f"   Cases: {Case.objects.count()}")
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