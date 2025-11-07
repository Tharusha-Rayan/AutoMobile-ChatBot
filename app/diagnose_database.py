"""
Database Diagnostic Tool - Check Availability Logic
This will show you what's actually in your database for November 09
"""

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from datetime import datetime, date

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

def check_date(check_date="2025-11-09"):
    """Check all relevant data for a specific date"""
    db = SessionLocal()
    
    print("="*70)
    print(f"DATABASE DIAGNOSTIC FOR: {check_date}")
    print("="*70)
    
    try:
        # 1. Check total employees
        print("\n1. TOTAL EMPLOYEES:")
        print("-"*70)
        total_emp = db.execute(text("SELECT COUNT(*) FROM employees")).scalar()
        print(f"Total employees in system: {total_emp}")
        
        # Show some employee IDs
        employees = db.execute(text("SELECT id FROM employees LIMIT 5")).fetchall()
        print(f"Sample employee IDs: {[emp[0] for emp in employees]}")
        
        # 2. Check leaves for this date
        print("\n2. LEAVES ON THIS DATE:")
        print("-"*70)
        
        # Check all leaves (regardless of status)
        all_leaves = db.execute(text("""
            SELECT leave_id, employee_id, leave_type, leave_status, leave_date
            FROM leaves 
            WHERE leave_date = :d
        """), {"d": check_date}).fetchall()
        
        print(f"Total leaves found: {len(all_leaves)}")
        for leave in all_leaves:
            print(f"  - Leave ID: {leave[0]}, Employee: {leave[1]}, Type: {leave[2]}, Status: {leave[3]}, Date: {leave[4]}")
        
        # Check specifically approved leaves
        approved_leaves = db.execute(text("""
            SELECT COUNT(*) FROM leaves 
            WHERE leave_date = :d 
            AND leave_status = 'APPROVED'
        """), {"d": check_date}).scalar()
        print(f"\nApproved leaves: {approved_leaves}")
        
        # Check fullday leaves specifically
        fullday_leaves = db.execute(text("""
            SELECT COUNT(*) FROM leaves 
            WHERE leave_date = :d 
            AND leave_status = 'APPROVED'
            AND leave_type = 'FULLDAY'
        """), {"d": check_date}).scalar()
        print(f"Approved FULLDAY leaves: {fullday_leaves}")
        
        # 3. Check appointments
        print("\n3. APPOINTMENTS ON THIS DATE:")
        print("-"*70)
        
        appointments = db.execute(text("""
            SELECT appointment_id, appointment_date, appointment_start_time, 
                   appointment_end_time, vehicl_id
            FROM appointments 
            WHERE appointment_date = :d
        """), {"d": check_date}).fetchall()
        
        print(f"Total appointments: {len(appointments)}")
        for apt in appointments:
            print(f"  - Appointment ID: {apt[0]}, Date: {apt[1]}, Time: {apt[2]}-{apt[3]}, Vehicle: {apt[4]}")
        
        # 4. Check job assignments for appointments
        print("\n4. JOB ASSIGNMENTS (Employees assigned to appointments):")
        print("-"*70)
        
        if appointments:
            for apt in appointments:
                job_assignments = db.execute(text("""
                    SELECT ja.employee_id, aj.appointment_job_id
                    FROM "job assignments" ja
                    JOIN "appointment jobs" aj ON ja.appointment_job_id = aj.appointment_job_id
                    WHERE aj.appointment_id = :apt_id
                """), {"apt_id": apt[0]}).fetchall()
                
                print(f"  Appointment {apt[0]} ({apt[2]}-{apt[3]}):")
                print(f"    Assigned employees: {[ja[0] for ja in job_assignments]}")
        
        # 5. Check vehicle types and required employees
        print("\n5. VEHICLE TYPES & REQUIRED EMPLOYEES:")
        print("-"*70)
        
        vehicle_types = db.execute(text("""
            SELECT vehicle_type, required_employee_count 
            FROM "services and modifications"
            GROUP BY vehicle_type, required_employee_count
            ORDER BY vehicle_type
        """)).fetchall()
        
        for vt in vehicle_types:
            print(f"  {vt[0]}: requires {vt[1]} employees")
        
        # 6. Simulate availability check for 9 AM slot
        print("\n6. SIMULATING AVAILABILITY CHECK FOR 9:00-10:00 SLOT:")
        print("-"*70)
        
        from datetime import time
        slot_start = time(9, 0)
        slot_end = time(10, 0)
        
        # Count leaves
        full_day_leaves = db.execute(text("""
            SELECT COUNT(*) FROM leaves 
            WHERE leave_date = :d 
            AND leave_status = 'APPROVED'
            AND leave_type = 'FULLDAY'
        """), {"d": check_date}).scalar() or 0
        
        # Count busy employees
        busy_employees = db.execute(text("""
            SELECT COUNT(DISTINCT employee_id)
            FROM "job assignments" ja
            JOIN "appointment jobs" aj ON ja.appointment_job_id = aj.appointment_job_id
            JOIN appointments a ON a.appointment_id = aj.appointment_id
            WHERE a.appointment_date = :d
            AND a.appointment_start_time < :end
            AND a.appointment_end_time > :start
        """), {"d": check_date, "start": slot_start, "end": slot_end}).scalar() or 0
        
        available = total_emp - full_day_leaves - busy_employees
        
        print(f"Total employees: {total_emp}")
        print(f"Full day leaves: {full_day_leaves}")
        print(f"Busy employees (in 9-10 slot): {busy_employees}")
        print(f"Available employees: {available}")
        
        # 7. Check data types and formats
        print("\n7. DATA TYPE CHECK:")
        print("-"*70)
        
        # Check leave_date format
        sample_leave = db.execute(text("""
            SELECT leave_date, pg_typeof(leave_date) as date_type
            FROM leaves 
            LIMIT 1
        """)).fetchone()
        if sample_leave:
            print(f"leave_date sample: {sample_leave[0]} (type: {sample_leave[1]})")
        
        # Check appointment_date format
        sample_apt = db.execute(text("""
            SELECT appointment_date, pg_typeof(appointment_date) as date_type
            FROM appointments 
            LIMIT 1
        """)).fetchone()
        if sample_apt:
            print(f"appointment_date sample: {sample_apt[0]} (type: {sample_apt[1]})")
        
        print("\n" + "="*70)
        print("DIAGNOSTIC COMPLETE")
        print("="*70)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    print("\n🔍 Database Diagnostic Tool\n")
    
    # Check November 09
    check_date("2025-11-09")
    
    print("\nWould you like to check another date? (Enter date in YYYY-MM-DD format or press Enter to exit)")
    custom_date = input("> ").strip()
    
    if custom_date:
        check_date(custom_date)