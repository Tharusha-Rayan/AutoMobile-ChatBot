


# from sqlalchemy.orm import Session
# from sqlalchemy import text
# from datetime import datetime, time, timedelta

# BUSINESS_START = 9
# BUSINESS_END = 18
# SLOT_MINUTES = 60

# def get_available_slots(date_str, vehicle_type, db: Session):
#     """
#     Get available appointment slots considering:
#     - Employee leaves (full day and half day)
#     - Existing appointments
#     - Required employee count for vehicle type
#     """
    
#     # Parse date
#     if date_str == "today":
#         target_date = datetime.now().date()
#     elif date_str == "tomorrow":
#         target_date = datetime.now().date() + timedelta(days=1)
#     else:
#         try:
#             target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
#         except:
#             return {"error": "Invalid date format"}
    
#     # Get required employees for this vehicle type
#     req_query = db.execute(text("""
#         SELECT required_employee_count 
#         FROM "services and modifications"
#         WHERE UPPER(vehicle_type) = UPPER(:vt) 
#         ORDER BY required_employee_count DESC LIMIT 1;
#     """), {"vt": vehicle_type}).fetchone()

#     required_employees = req_query[0] if req_query else 1

#     # Get total employees
#     total_emp = db.execute(text("SELECT COUNT(*) FROM employees")).scalar()

#     if not total_emp or total_emp == 0:
#         return {"error": "No employees available in the system"}

#     # Build time slots
#     slots = []
#     current_time = time(BUSINESS_START, 0)

#     while current_time < time(BUSINESS_END, 0):
#         slot_start = current_time
#         slot_end = (datetime.combine(target_date, current_time) + timedelta(minutes=SLOT_MINUTES)).time()
        
#         # Calculate available employees for this specific time slot
#         available_count = calculate_available_employees(
#             db, target_date, slot_start, slot_end, total_emp
#         )
        
#         # Check if we have enough employees for this slot
#         if available_count >= required_employees:
#             slots.append({
#                 "start": slot_start.strftime("%H:%M"),
#                 "end": slot_end.strftime("%H:%M"),
#                 "available_employees": available_count,
#                 "required_employees": required_employees
#             })
        
#         current_time = slot_end
        
#         # Break if we've gone past business hours
#         if current_time >= time(BUSINESS_END, 0):
#             break

#     return {
#         "date": target_date.isoformat(),
#         "vehicle_type": vehicle_type,
#         "total_employees": total_emp,
#         "required_employees": required_employees,
#         "available_slots": slots,
#         "total_slots": len(slots)
#     }


# def calculate_available_employees(db: Session, date, slot_start, slot_end, total_emp):
#     """
#     Calculate how many employees are available for a specific time slot
#     considering leaves and existing appointments
#     """
    
#     # Count employees on full day leave
#     full_day_leaves = db.execute(text("""
#         SELECT COUNT(*) FROM leaves 
#         WHERE leave_date = :d 
#         AND leave_status = 'APPROVED'
#         AND leave_type = 'FULLDAY'
#     """), {"d": date}).scalar() or 0
    
#     # Count employees on morning half-day leave (affects morning slots before 1 PM)
#     morning_leaves = 0
#     if slot_start < time(13, 0):
#         morning_leaves = db.execute(text("""
#             SELECT COUNT(*) FROM leaves 
#             WHERE leave_date = :d 
#             AND leave_status = 'APPROVED'
#             AND leave_type = 'HALFDAY_MORNING'
#         """), {"d": date}).scalar() or 0
    
#     # Count employees on evening half-day leave (affects afternoon/evening slots after 1 PM)
#     evening_leaves = 0
#     if slot_start >= time(13, 0):
#         evening_leaves = db.execute(text("""
#             SELECT COUNT(*) FROM leaves 
#             WHERE leave_date = :d 
#             AND leave_status = 'APPROVED'
#             AND leave_type = 'HALFDAY_EVENING'
#         """), {"d": date}).scalar() or 0
    
#     # Count employees busy with appointments during this slot
#     busy_employees = db.execute(text("""
#         SELECT COUNT(DISTINCT employee_id)
#         FROM "job assignments" ja
#         JOIN "appointment jobs" aj ON ja.appointment_job_id = aj.appointment_job_id
#         JOIN appointments a ON a.appointment_id = aj.appointment_id
#         WHERE a.appointment_date = :d
#         AND a.appointment_start_time < :end
#         AND a.appointment_end_time > :start
#     """), {"d": date, "start": slot_start, "end": slot_end}).scalar() or 0
    
#     # Calculate available employees
#     unavailable = full_day_leaves + morning_leaves + evening_leaves + busy_employees
#     available = total_emp - unavailable
    
#     return max(0, available)  # Ensure we don't return negative numbers


# def get_appointment_summary(db: Session, date_str=None):
#     """Get summary of appointments for a given date (for RAG context)"""
    
#     if not date_str or date_str == "today":
#         target_date = datetime.now().date()
#     elif date_str == "tomorrow":
#         target_date = datetime.now().date() + timedelta(days=1)
#     else:
#         try:
#             target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
#         except:
#             return {"error": "Invalid date format"}
    
#     # Get appointment count
#     appointment_count = db.execute(text("""
#         SELECT COUNT(*) FROM appointments 
#         WHERE appointment_date = :d
#     """), {"d": target_date}).scalar() or 0
    
#     # Get leave count
#     leave_count = db.execute(text("""
#         SELECT COUNT(*) FROM leaves 
#         WHERE leave_date = :d 
#         AND leave_status = 'APPROVED'
#     """), {"d": target_date}).scalar() or 0
    
#     # Get total employees
#     total_emp = db.execute(text("SELECT COUNT(*) FROM employees")).scalar() or 0
    
#     return {
#         "date": target_date.isoformat(),
#         "total_appointments": appointment_count,
#         "employees_on_leave": leave_count,
#         "total_employees": total_emp,
#         "available_employees": max(0, total_emp - leave_count)
#     }



from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import datetime, time, timedelta

BUSINESS_START = 9
BUSINESS_END = 18
SLOT_MINUTES = 60

def get_available_slots(date_str, vehicle_type, db: Session):
    """
    Get available appointment slots considering:
    - Employee leaves (full day and half day)
    - Existing appointments
    - Required employee count for vehicle type
    """
    
    print(f"\n{'='*60}")
    print(f"CHECKING AVAILABILITY FOR: {vehicle_type} on {date_str}")
    print(f"{'='*60}")
    
    # Parse date
    if date_str == "today":
        target_date = datetime.now().date()
    elif date_str == "tomorrow":
        target_date = datetime.now().date() + timedelta(days=1)
    else:
        try:
            target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except:
            return {"error": "Invalid date format"}
    
    print(f"Target date parsed as: {target_date} (type: {type(target_date)})")
    
    # Get required employees for this vehicle type
    req_query = db.execute(text("""
        SELECT required_employee_count 
        FROM "services and modifications"
        WHERE UPPER(vehicle_type) = UPPER(:vt) 
        ORDER BY required_employee_count DESC LIMIT 1;
    """), {"vt": vehicle_type}).fetchone()

    required_employees = req_query[0] if req_query else 1
    print(f"Required employees for {vehicle_type}: {required_employees}")

    # Get total employees
    total_emp = db.execute(text("SELECT COUNT(*) FROM employees")).scalar()
    print(f"Total employees in system: {total_emp}")

    if not total_emp or total_emp == 0:
        return {"error": "No employees available in the system"}

    # Check leaves for this date
    all_leaves = db.execute(text("""
        SELECT COUNT(*), leave_type, leave_status
        FROM leaves 
        WHERE leave_date = :d
        GROUP BY leave_type, leave_status
    """), {"d": target_date}).fetchall()
    
    print(f"Leaves found:")
    for leave_info in all_leaves:
        print(f"  - {leave_info[0]} leaves: Type={leave_info[1]}, Status={leave_info[2]}")
    
    # Check appointments for this date
    appointments_count = db.execute(text("""
        SELECT COUNT(*) FROM appointments 
        WHERE appointment_date = :d
    """), {"d": target_date}).scalar()
    
    print(f"Appointments found: {appointments_count}")

    # Build time slots
    slots = []
    current_time = time(BUSINESS_START, 0)

    while current_time < time(BUSINESS_END, 0):
        slot_start = current_time
        slot_end = (datetime.combine(target_date, current_time) + timedelta(minutes=SLOT_MINUTES)).time()
        
        # Calculate available employees for this specific time slot
        available_count = calculate_available_employees(
            db, target_date, slot_start, slot_end, total_emp
        )
        
        print(f"  Slot {slot_start}-{slot_end}: {available_count} available, {required_employees} required", end="")
        
        # Check if we have enough employees for this slot
        if available_count >= required_employees:
            slots.append({
                "start": slot_start.strftime("%H:%M"),
                "end": slot_end.strftime("%H:%M"),
                "available_employees": available_count,
                "required_employees": required_employees
            })
            print(" ✓ AVAILABLE")
        else:
            print(" ✗ NOT AVAILABLE")
        
        current_time = slot_end
        
        # Break if we've gone past business hours
        if current_time >= time(BUSINESS_END, 0):
            break

    print(f"\nTotal available slots: {len(slots)}")
    print(f"{'='*60}\n")

    return {
        "date": target_date.isoformat(),
        "vehicle_type": vehicle_type,
        "total_employees": total_emp,
        "required_employees": required_employees,
        "available_slots": slots,
        "total_slots": len(slots)
    }


def calculate_available_employees(db: Session, date, slot_start, slot_end, total_emp):
    """
    Calculate how many employees are available for a specific time slot
    considering leaves and existing appointments
    """
    
    # Count employees on full day leave
    full_day_leaves = db.execute(text("""
        SELECT COUNT(*) FROM leaves 
        WHERE leave_date = :d 
        AND leave_status = 'APPROVED'
        AND leave_type = 'FULLDAY'
    """), {"d": date}).scalar() or 0
    
    # Count employees on morning half-day leave (affects morning slots before 1 PM)
    morning_leaves = 0
    if slot_start < time(13, 0):
        morning_leaves = db.execute(text("""
            SELECT COUNT(*) FROM leaves 
            WHERE leave_date = :d 
            AND leave_status = 'APPROVED'
            AND leave_type = 'HALFDAY_MORNING'
        """), {"d": date}).scalar() or 0
    
    # Count employees on evening half-day leave (affects afternoon/evening slots after 1 PM)
    evening_leaves = 0
    if slot_start >= time(13, 0):
        evening_leaves = db.execute(text("""
            SELECT COUNT(*) FROM leaves 
            WHERE leave_date = :d 
            AND leave_status = 'APPROVED'
            AND leave_type = 'HALFDAY_EVENING'
        """), {"d": date}).scalar() or 0
    
    # Count employees busy with appointments during this slot
    busy_employees = db.execute(text("""
        SELECT COUNT(DISTINCT employee_id)
        FROM "job assignments" ja
        JOIN "appointment jobs" aj ON ja.appointment_job_id = aj.appointment_job_id
        JOIN appointments a ON a.appointment_id = aj.appointment_id
        WHERE a.appointment_date = :d
        AND a.appointment_start_time < :end
        AND a.appointment_end_time > :start
    """), {"d": date, "start": slot_start, "end": slot_end}).scalar() or 0
    
    # Calculate available employees
    unavailable = full_day_leaves + morning_leaves + evening_leaves + busy_employees
    available = total_emp - unavailable
    
    return max(0, available)  # Ensure we don't return negative numbers


def get_appointment_summary(db: Session, date_str=None):
    """Get summary of appointments for a given date (for RAG context)"""
    
    if not date_str or date_str == "today":
        target_date = datetime.now().date()
    elif date_str == "tomorrow":
        target_date = datetime.now().date() + timedelta(days=1)
    else:
        try:
            target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except:
            return {"error": "Invalid date format"}
    
    # Get appointment count
    appointment_count = db.execute(text("""
        SELECT COUNT(*) FROM appointments 
        WHERE appointment_date = :d
    """), {"d": target_date}).scalar() or 0
    
    # Get leave count
    leave_count = db.execute(text("""
        SELECT COUNT(*) FROM leaves 
        WHERE leave_date = :d 
        AND leave_status = 'APPROVED'
    """), {"d": target_date}).scalar() or 0
    
    # Get total employees
    total_emp = db.execute(text("SELECT COUNT(*) FROM employees")).scalar() or 0
    
    return {
        "date": target_date.isoformat(),
        "total_appointments": appointment_count,
        "employees_on_leave": leave_count,
        "total_employees": total_emp,
        "available_employees": max(0, total_emp - leave_count)
    }