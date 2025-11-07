# from pydantic import BaseModel

# class ChatRequest(BaseModel):
#     message: str

# class ChatResponse(BaseModel):
#     response: str
#     status: str = "success"
#     data: dict | None = None



from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List

class ChatRequest(BaseModel):
    message: str = Field(..., description="User's message to the chatbot")
    session_id: Optional[str] = Field(default="default", description="Session ID for conversation tracking")
    
    class Config:
        json_schema_extra = {
            "example": {
                "message": "I need to book an appointment for my car tomorrow",
                "session_id": "user123"
            }
        }

class ChatResponse(BaseModel):
    response: str = Field(..., description="Chatbot's response message")
    status: str = Field(default="success", description="Status of the request (success/error)")
    data: Optional[Dict[str, Any]] = Field(default=None, description="Additional data (slots, parameters, etc.)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "response": "I found 5 available slots for your car tomorrow",
                "status": "success",
                "data": {
                    "available_slots": [
                        {"start": "09:00", "end": "10:00"},
                        {"start": "10:00", "end": "11:00"}
                    ],
                    "total_slots": 5,
                    "date": "2025-11-07",
                    "vehicle_type": "CAR"
                }
            }
        }

class SlotInfo(BaseModel):
    start: str = Field(..., description="Slot start time (HH:MM format)")
    end: str = Field(..., description="Slot end time (HH:MM format)")
    available_employees: Optional[int] = Field(None, description="Number of available employees")
    required_employees: Optional[int] = Field(None, description="Number of required employees")

class AvailabilityResponse(BaseModel):
    date: str = Field(..., description="Date in ISO format (YYYY-MM-DD)")
    vehicle_type: str = Field(..., description="Vehicle type (CAR, VAN, TRUCK, SUV)")
    available_slots: List[SlotInfo] = Field(..., description="List of available time slots")
    total_slots: int = Field(..., description="Total number of available slots")
    total_employees: Optional[int] = Field(None, description="Total employees in system")
    required_employees: Optional[int] = Field(None, description="Employees required for this service")