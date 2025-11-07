from sqlalchemy import Column, Integer, String, Date, Time, ForeignKey, Enum
from sqlalchemy.orm import relationship
from database import Base
import enum

class LeaveType(enum.Enum):
    FULLDAY = "FULLDAY"
    HALFDAY_MORNING = "HALFDAY_MORNING"
    HALFDAY_EVENING = "HALFDAY_EVENING"

class LeaveStatus(enum.Enum):
    NEW = "NEW"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"

class Leaves(Base):
    __tablename__ = "leaves"

    leave_id = Column(Integer, primary_key=True)
    leave_type = Column(Enum(LeaveType))
    leave_date = Column(Date)
    leave_status = Column(Enum(LeaveStatus))
    employee_id = Column(Integer, ForeignKey("employees.id"))

class Employees(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True)

class Appointments(Base):
    __tablename__ = "appointments"

    appointment_id = Column(Integer, primary_key=True)
    appointment_date = Column(Date)
    appointment_start_time = Column(Time)
    appointment_end_time = Column(Time)
    vehicl_id = Column(Integer)

class AppointmentJobs(Base):
    __tablename__ = "appointment jobs"

    appointment_job_id = Column(Integer, primary_key=True)
    appointment_id = Column(Integer, ForeignKey("appointments.appointment_id"))
    service_item_id = Column(Integer)

class JobAssignments(Base):
    __tablename__ = "job assignments"

    job_assignment_id = Column(Integer, primary_key=True)
    appointment_job_id = Column(Integer, ForeignKey("appointment jobs.appointment_job_id"))
    employee_id = Column(Integer, ForeignKey("employees.id"))

class Services(Base):
    __tablename__ = "services and modifications"

    service_item_id = Column(Integer, primary_key=True)
    required_employee_count = Column(Integer)
    vehicle_type = Column(String)
