from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import get_db
from schemas import ChatRequest, ChatResponse
from services.availability_service import get_available_slots, get_appointment_summary
from services.gemini_service import chatbot_orchestrator
from datetime import datetime, timedelta
from sqlalchemy import text
import os

app = FastAPI(title="Automobile Service Appointment Chatbot", version="1.0.0")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Store conversation state with accumulated parameters
conversation_states = {}


@app.get("/")
async def root():
    return {
        "message": "Automobile Service Appointment Chatbot API",
        "endpoints": {
            "chat": "/api/chat/",
            "health": "/health"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


@app.post("/api/chat/", response_model=ChatResponse)
async def chat_bot(req: ChatRequest, db: Session = Depends(get_db)):
    """
    Main chatbot endpoint with improved conversation memory
    """
    
    try:
        user_message = req.message.strip()
        session_id = req.session_id if hasattr(req, 'session_id') else "default"
        
        if not user_message:
            return ChatResponse(
                response="I didn't receive any message. How can I help you today?",
                status="error"
            )
        
        # Initialize or get conversation state for this session
        if session_id not in conversation_states:
            conversation_states[session_id] = {
                "vehicle_type": None,
                "date": None,
                "history": ""
            }
        
        session_state = conversation_states[session_id]
        
        # Build conversation context from history
        conversation_context = session_state["history"]
        
        # Extract parameters from current message
        parameters = await chatbot_orchestrator.extract_parameters(
            user_message, 
            conversation_context
        )
        
        print(f"\n{'='*60}")
        print(f"Session: {session_id}")
        print(f"User: {user_message}")
        print(f"Extracted: {parameters}")
        print(f"Current State: vehicle={session_state['vehicle_type']}, date={session_state['date']}")
        
        # IMPORTANT: Merge new parameters with existing state (accumulate information)
        if parameters.get("vehicle_type"):
            session_state["vehicle_type"] = parameters["vehicle_type"]
        
        if parameters.get("date"):
            session_state["date"] = parameters["date"]
        
        # Check what we have so far
        vehicle_type = session_state["vehicle_type"]
        date = session_state["date"]
        
        print(f"After merge: vehicle={vehicle_type}, date={date}")
        print(f"{'='*60}\n")
        
        # Determine what information is still missing
        missing_info = []
        if not vehicle_type:
            missing_info.append("vehicle_type")
        if not date:
            missing_info.append("date")
        
        # If we have all information, check availability
        if vehicle_type and date:
            # Convert date formats
            if date == "today":
                date = datetime.now().strftime("%Y-%m-%d")
            elif date == "tomorrow":
                date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
            
            # Query database for availability
            availability_data = get_available_slots(date, vehicle_type, db)
            appointment_summary = get_appointment_summary(db, date)
            
            # Prepare context for response generation
            context_data = {
                "availability": availability_data,
                "summary": appointment_summary,
                "query_params": {
                    "vehicle_type": vehicle_type,
                    "date": date
                }
            }
            
            # Generate response
            response_text = await chatbot_orchestrator.generate_response(
                user_message,
                context_data=context_data
            )
            
            # Update conversation history
            session_state["history"] = f"{conversation_context}\nUser: {user_message}\nBot: {response_text}"
            
            # Clear parameters after successful query (ready for new query)
            session_state["vehicle_type"] = None
            session_state["date"] = None
            
            return ChatResponse(
                response=response_text,
                status="success",
                data={
                    "available_slots": availability_data.get("available_slots", []),
                    "total_slots": availability_data.get("total_slots", 0),
                    "date": availability_data.get("date"),
                    "vehicle_type": vehicle_type
                }
            )
        
        else:
            # Missing information - ask for it
            response_data = {
                "missing_info": missing_info,
                "current_params": {
                    "vehicle_type": vehicle_type,
                    "date": date
                }
            }
            
            # Create a specific prompt that acknowledges what we already have
            prompt_additions = []
            if vehicle_type:
                prompt_additions.append(f"We already know the vehicle type is {vehicle_type}.")
            if date:
                prompt_additions.append(f"We already know the date is {date}.")
            
            context_message = " ".join(prompt_additions) if prompt_additions else ""
            
            enhanced_message = f"{user_message}. [Context: {context_message} Missing: {', '.join(missing_info)}]"
            
            response_text = await chatbot_orchestrator.generate_response(
                enhanced_message,
                context_data=response_data
            )
            
            # Update conversation history
            session_state["history"] = f"{conversation_context}\nUser: {user_message}\nBot: {response_text}"
            
            return ChatResponse(
                response=response_text,
                status="success",
                data=response_data
            )
    
    except Exception as e:
        print(f"Error in chat_bot: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return ChatResponse(
            response="I apologize, but I encountered an error processing your request. Please try again.",
            status="error",
            data={"error": str(e)}
        )


@app.delete("/api/chat/session/{session_id}")
async def clear_session(session_id: str):
    """Clear conversation history for a session"""
    if session_id in conversation_states:
        del conversation_states[session_id]
        return {"message": "Session cleared", "session_id": session_id}
    return {"message": "Session not found", "session_id": session_id}


@app.get("/api/vehicle-types")
async def get_vehicle_types(db: Session = Depends(get_db)):
    """Get available vehicle types from database"""
    try:
        result = db.execute(text("""
            SELECT DISTINCT vehicle_type 
            FROM "services and modifications"
            ORDER BY vehicle_type
        """)).fetchall()
        
        vehicle_types = [row[0] for row in result]
        return {"vehicle_types": vehicle_types}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================
# DEBUG ENDPOINTS
# ============================================================

@app.get("/debug/database-status")
async def debug_database_status(db: Session = Depends(get_db)):
    """Quick database health check"""
    try:
        checks = {}
        
        emp_count = db.execute(text("SELECT COUNT(*) FROM employees")).scalar()
        checks['employees'] = {"count": emp_count, "status": "✓" if emp_count > 0 else "✗"}
        
        apt_count = db.execute(text("""
            SELECT COUNT(*) FROM appointments 
            WHERE appointment_date = '2025-11-09'
        """)).scalar()
        checks['appointments_nov09'] = {"count": apt_count, "status": "✓" if apt_count > 0 else "✗"}
        
        leave_count = db.execute(text("""
            SELECT COUNT(*) FROM leaves 
            WHERE leave_date = '2025-11-09'
        """)).scalar()
        checks['leaves_nov09'] = {"count": leave_count, "status": "✓" if leave_count > 0 else "✗"}
        
        vt_count = db.execute(text("""
            SELECT COUNT(DISTINCT vehicle_type) FROM "services and modifications"
        """)).scalar()
        checks['vehicle_types'] = {"count": vt_count, "status": "✓" if vt_count > 0 else "✗"}
        
        return {
            "database_connected": True,
            "checks": checks,
            "overall_status": "✓ Database is working!" if all(c['status'] == "✓" for c in checks.values()) else "⚠ Some tables are empty"
        }
    except Exception as e:
        return {
            "database_connected": False,
            "error": str(e)
        }


@app.get("/debug/availability-verbose/{date}/{vehicle_type}")
async def debug_availability_verbose(date: str, vehicle_type: str, db: Session = Depends(get_db)):
    """Detailed step-by-step availability check"""
    try:
        print(f"\n{'='*70}")
        print(f"🔍 VERBOSE AVAILABILITY CHECK")
        print(f"Date: {date}, Vehicle: {vehicle_type}")
        print(f"{'='*70}\n")
        
        total_emp = db.execute(text("SELECT COUNT(*) FROM employees")).scalar()
        print(f"Step 1: Total employees = {total_emp}")
        
        req = db.execute(text("""
            SELECT MIN(required_employee_count)
            FROM "services and modifications"
            WHERE UPPER(vehicle_type) = UPPER(:vt)
        """), {"vt": vehicle_type}).scalar()
        print(f"Step 2: Required for {vehicle_type} = {req}")
        
        all_reqs = db.execute(text("""
            SELECT required_employee_count, service_item_id
            FROM "services and modifications"
            WHERE UPPER(vehicle_type) = UPPER(:vt)
        """), {"vt": vehicle_type}).fetchall()
        print(f"Step 3: All {vehicle_type} requirements: {[(r[0], r[1]) for r in all_reqs]}")
        
        leaves = db.execute(text("""
            SELECT leave_id, employee_id, leave_type, leave_status
            FROM leaves 
            WHERE leave_date = :d
        """), {"d": date}).fetchall()
        print(f"Step 4: Total leaves on {date} = {len(leaves)}")
        for leave in leaves:
            print(f"  - Leave {leave[0]}: Employee {leave[1]}, {leave[2]}, {leave[3]}")
        
        approved_leaves = db.execute(text("""
            SELECT COUNT(*) FROM leaves 
            WHERE leave_date = :d AND leave_status = 'APPROVED'
        """), {"d": date}).scalar() or 0
        print(f"  - Approved leaves = {approved_leaves}")
        
        apt_count = db.execute(text("""
            SELECT COUNT(*) FROM appointments 
            WHERE appointment_date = :d
        """), {"d": date}).scalar()
        print(f"Step 5: Appointments on {date} = {apt_count}")
        
        print(f"\nStep 6: Analyzing 9:00-10:00 slot:")
        
        full_leaves = db.execute(text("""
            SELECT COUNT(*) FROM leaves 
            WHERE leave_date = :d 
            AND leave_status = 'APPROVED'
            AND leave_type = 'FULLDAY'
        """), {"d": date}).scalar() or 0
        print(f"  - Full day leaves: {full_leaves}")
        
        busy = db.execute(text("""
            SELECT COUNT(DISTINCT ja.employee_id)
            FROM "job assignments" ja
            JOIN "appointment jobs" aj ON ja.appointment_job_id = aj.appointment_job_id
            JOIN appointments a ON a.appointment_id = aj.appointment_id
            WHERE a.appointment_date = :d
            AND a.appointment_start_time < '10:00:00'
            AND a.appointment_end_time > '09:00:00'
        """), {"d": date}).scalar() or 0
        print(f"  - Busy employees: {busy}")
        
        available = total_emp - full_leaves - busy
        print(f"  - Calculation: {total_emp} - {full_leaves} - {busy} = {available}")
        print(f"  - Required: {req}")
        print(f"  - Slot status: {'✓ AVAILABLE' if available >= req else '✗ NOT AVAILABLE'}")
        
        print(f"\n{'='*70}\n")
        
        return {
            "success": True,
            "date": date,
            "vehicle_type": vehicle_type,
            "analysis": {
                "total_employees": total_emp,
                "required_employees": req,
                "all_requirements": [r[0] for r in all_reqs],
                "leaves_count": len(leaves),
                "approved_leaves": approved_leaves,
                "appointments_count": apt_count,
                "slot_9_10": {
                    "full_day_leaves": full_leaves,
                    "busy_employees": busy,
                    "available_employees": available,
                    "is_available": available >= req
                }
            },
            "note": "⚠️ IMPORTANT: Check your TERMINAL for detailed output!"
        }
        
    except Exception as e:
        print(f"\n ERROR: {e}\n")
        import traceback
        traceback.print_exc()
        
        return {
            "success": False,
            "error": str(e)
        }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)