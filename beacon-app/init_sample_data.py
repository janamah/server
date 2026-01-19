#!/usr/bin/env python3
"""
Development initialization script for Beacon Detection System

Creates sample data for testing:
- 5 students
- 3 gateways
- Sample beacon events
"""

from database import SessionLocal, init_db, engine
from models import Student, Gateway, BeaconLog
from datetime import datetime, timedelta
import random

def init_sample_data():
    """Create sample students, gateways, and logs for testing"""
    
    # Initialize database
    init_db()
    
    db = SessionLocal()
    
    try:
        # Check if already populated
        if db.query(Student).count() > 0:
            print("Database already populated, skipping sample data")
            return
        
        # Create gateways
        gateways = [
            Gateway(gateway_id='GATEWAY_ENTRANCE', location='Main Entrance'),
            Gateway(gateway_id='GATEWAY_CLASSROOM_A', location='Classroom A'),
            Gateway(gateway_id='GATEWAY_LIBRARY', location='Library'),
        ]
        db.add_all(gateways)
        db.flush()
        
        # Create students
        students = [
            Student(
                student_name='Alice Johnson',
                student_number='S001',
                class_name='Class A',
                uuid='550e8400-e29b-41d4-a716-446655440001',
                mac_address='AA:BB:CC:DD:EE:01',
                active=True
            ),
            Student(
                student_name='Bob Smith',
                student_number='S002',
                class_name='Class A',
                uuid='550e8400-e29b-41d4-a716-446655440002',
                mac_address='AA:BB:CC:DD:EE:02',
                active=True
            ),
            Student(
                student_name='Carol White',
                student_number='S003',
                class_name='Class B',
                uuid='550e8400-e29b-41d4-a716-446655440003',
                mac_address='AA:BB:CC:DD:EE:03',
                active=True
            ),
            Student(
                student_name='David Brown',
                student_number='S004',
                class_name='Class B',
                uuid='550e8400-e29b-41d4-a716-446655440004',
                mac_address='AA:BB:CC:DD:EE:04',
                active=True
            ),
            Student(
                student_name='Eve Davis',
                student_number='S005',
                class_name='Class C',
                uuid='550e8400-e29b-41d4-a716-446655440005',
                active=False  # Inactive student
            ),
        ]
        db.add_all(students)
        db.flush()
        
        # Create sample beacon logs (last 7 days)
        now = datetime.utcnow()
        for days_ago in range(7):
            day = now - timedelta(days=days_ago)
            
            # 5-15 logs per day, random students and gateways
            num_logs = random.randint(5, 15)
            for _ in range(num_logs):
                student = random.choice(students[:4])  # Only active students
                gateway = random.choice(gateways)
                log_time = day.replace(
                    hour=random.randint(7, 17),
                    minute=random.randint(0, 59),
                    second=random.randint(0, 59)
                )
                
                beacon_log = BeaconLog(
                    student_id=student.id,
                    gateway_id=gateway.id,
                    rssi=random.randint(-70, -30),  # Typical RSSI range
                    timestamp=log_time
                )
                db.add(beacon_log)
        
        db.commit()
        
        # Print summary
        print("\n" + "="*50)
        print("SAMPLE DATA CREATED")
        print("="*50)
        print(f"[OK] Gateways: {db.query(Gateway).count()}")
        print(f"[OK] Students (active): {db.query(Student).filter(Student.active==True).count()}")
        print(f"[OK] Students (inactive): {db.query(Student).filter(Student.active==False).count()}")
        print(f"[OK] Beacon Logs: {db.query(BeaconLog).count()}")
        print("\nTest Student UUIDs:")
        for i, student in enumerate(students[:4], 1):
            print(f"  {i}. {student.student_name}: {student.uuid}")
        print(f"\nTest Gateway IDs:")
        for i, gateway in enumerate(gateways, 1):
            print(f"  {i}. {gateway.gateway_id}")
        print("\n" + "="*50)
        
    finally:
        db.close()


if __name__ == '__main__':
    init_sample_data()
