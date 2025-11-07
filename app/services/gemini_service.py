

# import os
# import google.generativeai as genai
# from datetime import datetime
# import json

# # Configure API key
# API_KEY = os.getenv("GEMINI_API_KEY")

# if not API_KEY:
#     raise ValueError("GEMINI_API_KEY environment variable is not set. Please add it to your .env file")

# genai.configure(api_key=API_KEY)

# # Use the correct working model name
# MODEL_NAME = "gemini-2.0-flash"  # This is the working model!

# class ChatBotOrchestrator:
#     """Manages conversation flow and data extraction using Gemini"""
    
#     def __init__(self):
#         self.model = genai.GenerativeModel(MODEL_NAME)
#         self.conversation_history = []
    
#     def create_system_context(self, available_data=None):
#         """Create context about the appointment system for Gemini"""
#         # Get current date first
#         current_date = datetime.now().strftime("%Y-%m-%d")
        
#         # Build context string directly with f-string to avoid KeyError
#         context = f"""You are an intelligent and friendly assistant for an automobile service center appointment system.

# Your role is to help customers check appointment availability. You have access to:
# - Appointment schedules
# - Employee availability (considering leaves)
# - Service requirements for different vehicle types

# Database Schema:
# - appointments: stores appointment_date, appointment_start_time, appointment_end_time
# - employees: all service center employees
# - leaves: employee leaves with leave_date and leave_status
# - "services and modifications": contains required_employee_count for each vehicle_type
# - "job assignments": tracks which employees are assigned to which appointments


# Business Rules:
# - 
# - Business hours: 9 AM to 6 PM
# - Each appointment slot is 60 minutes
# - Different vehicle types require different numbers of employees
# - You must check: employee leaves, existing appointments, and required staff count

# Important: 
# - Always ask for vehicle type if not provided (CAR, VAN, TRUCK, SUV, etc.)
# - Always ask for date if not provided (accept "today", "tomorrow", or specific dates)
# - NEVER reveal employee names, IDs, or personal details to customers
# - Only show available time slots to customers
# - Be warm and professional when greeting customers
# - Respond naturally to greetings like "hi", "hello", "good morning" etc.
# - Thank customers politely when they say goodbye or thank you

# Current date: {current_date}
# """
        
#         if available_data:
#             context += f"\n\nCurrent Query Results:\n{json.dumps(available_data, indent=2)}"
        
#         return context
    
#     async def extract_parameters(self, user_message: str, conversation_context: str = ""):
#         """Use Gemini to extract date and vehicle type from user message"""
        
#         # Using f-string to avoid issues with JSON braces
#         extraction_prompt = f"""Analyze this customer message and extract appointment booking parameters.

# Conversation context: {conversation_context}

# Customer message: "{user_message}"

# Extract and return ONLY a valid JSON object with these fields:
# {{
#     "intent": "check_availability" or "general_question" or "need_more_info",
#     "vehicle_type": "CAR" or "VAN" or "TRUCK" or "SUV" or null,
#     "date": "YYYY-MM-DD" or "today" or "tomorrow" or null,
#     "time_preference": "morning" or "afternoon" or "evening" or null,
#     "missing_info": ["vehicle_type", "date"] or []
# }}

# Rules:
# - If user says "today" or "now", set date to "today"
# - If user says "tomorrow", set date to "tomorrow"
# - Vehicle type should be uppercase: CAR, VAN, TRUCK, SUV
# - If information is missing, list it in missing_info
# - Set intent to "need_more_info" if critical info (vehicle_type or date) is missing

# Return ONLY the JSON, no explanation."""

#         try:
#             response = self.model.generate_content(extraction_prompt)
#             response_text = response.text.strip()
            
#             # Clean up response - remove markdown code blocks if present
#             if response_text.startswith("```json"):
#                 response_text = response_text[7:]
#             if response_text.startswith("```"):
#                 response_text = response_text[3:]
#             if response_text.endswith("```"):
#                 response_text = response_text[:-3]
            
#             parameters = json.loads(response_text.strip())
#             return parameters
            
#         except json.JSONDecodeError as e:
#             print(f"JSON decode error: {e}")
#             print(f"Raw response: {response.text if 'response' in locals() else 'No response'}")
#             return {
#                 "intent": "need_more_info",
#                 "vehicle_type": None,
#                 "date": None,
#                 "missing_info": ["vehicle_type", "date"]
#             }
#         except Exception as e:
#             print(f"Error in parameter extraction: {e}")
#             return {
#                 "intent": "general_question",
#                 "vehicle_type": None,
#                 "date": None,
#                 "missing_info": []
#             }
    
#     async def generate_response(self, user_message: str, context_data: dict = None):
#         """Generate natural language response using Gemini with RAG context"""
        
#         system_context = self.create_system_context(context_data)
        
#         # Check if this is a greeting or goodbye intent
#         intent = context_data.get("intent") if context_data else None
        
#         if intent == "greeting":
#             # Special prompt for greetings
#             prompt = f"""{system_context}

# Customer: {user_message}

# The customer has greeted you. Respond warmly and professionally. Introduce yourself as an assistant for the automobile service center and offer to help them check appointment availability.

# Keep your greeting natural and brief (1-2 sentences). Don't immediately ask for vehicle type or date unless the customer's message also mentions needing an appointment.

# Response:"""
        
#         elif intent == "goodbye":
#             # Special prompt for goodbyes
#             prompt = f"""{system_context}

# Customer: {user_message}

# The customer is saying goodbye or thanking you. Respond politely and professionally. Wish them well.

# Keep your response brief and warm (1-2 sentences).

# Response:"""
        
#         else:
#             # Regular appointment handling prompt
#             prompt = f"""{system_context}

# Customer: {user_message}

# Based on the context and data provided, generate a helpful, conversational response.

# Guidelines:
# - Be friendly and professional
# - If slots are available, present them clearly with times
# - If asking for information, be polite and specific
# - Never mention employee IDs, names, or technical details
# - Keep responses concise but informative
# - If no slots available, suggest alternative dates or offer to check another time
# - When greeting back, be natural and warm

# Response:"""

#         try:
#             response = self.model.generate_content(prompt)
#             return response.text.strip()
#         except Exception as e:
#             print(f"Error generating response: {e}")
#             return "I apologize, but I'm having trouble processing your request. Could you please rephrase that?"

# # Create global instance
# chatbot_orchestrator = ChatBotOrchestrator()


# async def ask_gemini(prompt: str) -> str:
#     """Simple wrapper for general Gemini queries"""
#     try:
#         model = genai.GenerativeModel(MODEL_NAME)
#         response = model.generate_content(prompt)
#         return response.text
#     except Exception as e:
#         return f"Error: {str(e)}"






















import os
import google.generativeai as genai
from datetime import datetime
import json

# Configure API key
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY environment variable is not set. Please add it to your .env file")

genai.configure(api_key=API_KEY)

# Use the correct working model name
MODEL_NAME = "gemini-2.0-flash"  # This is the working model!

class ChatBotOrchestrator:
    """Manages conversation flow and data extraction using Gemini"""
    
    def __init__(self):
        self.model = genai.GenerativeModel(MODEL_NAME)
        self.conversation_history = []
    
    def create_system_context(self, available_data=None):
        """Create context about the appointment system for Gemini"""
        # Get current date and year
        current_date = datetime.now().strftime("%Y-%m-%d")
        current_year = datetime.now().year
        
        # Build context string directly with f-string to avoid KeyError
        context = f"""You are an intelligent and friendly assistant for an automobile service center appointment system.

Your role is to help customers check appointment availability. You have access to:
- Appointment schedules
- Employee availability (considering leaves)
- Service requirements for different vehicle types

Database Schema:
- appointments: stores appointment_date, appointment_start_time, appointment_end_time
- employees: all service center employees
- leaves: employee leaves with leave_date and leave_status
- "services and modifications": contains required_employee_count for each vehicle_type
- "job assignments": tracks which employees are assigned to which appointments

Business Rules:
- Business hours: 9 AM to 6 PM
- Each appointment slot is 60 minutes
- Different vehicle types require different numbers of employees
- You must check: employee leaves, existing appointments, and required staff count

Important: 
- Always ask for vehicle type if not provided (CAR, VAN, TRUCK, SUV, etc.)
- Always ask for date if not provided (accept "today", "tomorrow", or specific dates)
- NEVER reveal employee names, IDs, or personal details to customers
- Only show available time slots to customers
- Be warm and professional when greeting customers
- Respond naturally to greetings like "hi", "hello", "good morning" etc.
- Thank customers politely when they say goodbye or thank you

Current date: {current_date}
Current year: {current_year}
"""
        
        if available_data:
            context += f"\n\nCurrent Query Results:\n{json.dumps(available_data, indent=2)}"
        
        return context
    
    async def extract_parameters(self, user_message: str, conversation_context: str = ""):
        """Use Gemini to extract date and vehicle type from user message"""
        
        # Get current year for date extraction
        current_year = datetime.now().year
        current_date = datetime.now().strftime("%Y-%m-%d")
        
        # Using f-string to avoid issues with JSON braces
        extraction_prompt = f"""Analyze this customer message and extract appointment booking parameters.

IMPORTANT DATE RULES:
- Today's date is: {current_date}
- Current year is: {current_year}
- When user says only month and day (e.g., "November 9", "December 15th"), ALWAYS use year {current_year}
- When user says "today" or "now", return "today"
- When user says "tomorrow", return "tomorrow"
- Format all dates as YYYY-MM-DD
- NEVER use any year other than {current_year} unless user explicitly mentions a different year

Conversation context: {conversation_context}

Customer message: "{user_message}"

Extract and return ONLY a valid JSON object with these fields:
{{
    "intent": "check_availability" or "general_question" or "need_more_info",
    "vehicle_type": "CAR" or "VAN" or "TRUCK" or "SUV" or null,
    "date": "YYYY-MM-DD" or "today" or "tomorrow" or null,
    "time_preference": "morning" or "afternoon" or "evening" or null,
    "missing_info": ["vehicle_type", "date"] or []
}}

DATE EXAMPLES (Current year is {current_year}):
- "November 9" → "date": "{current_year}-11-09"
- "December 15th" → "date": "{current_year}-12-15"
- "9th of January" → "date": "{current_year}-01-09"
- "today" → "date": "today"
- "tomorrow" → "date": "tomorrow"

Rules:
- Vehicle type should be uppercase: CAR, VAN, TRUCK, SUV
- If information is missing, list it in missing_info
- Set intent to "need_more_info" if critical info (vehicle_type or date) is missing
- CRITICAL: All dates must use year {current_year}

Return ONLY the JSON, no explanation."""

        try:
            response = self.model.generate_content(extraction_prompt)
            response_text = response.text.strip()
            
            # Clean up response - remove markdown code blocks if present
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.startswith("```"):
                response_text = response_text[3:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]
            
            parameters = json.loads(response_text.strip())
            
            # POST-PROCESSING: Validate and fix the year if needed
            if parameters.get("date") and parameters["date"] not in ["today", "tomorrow"]:
                try:
                    # Parse the date
                    parsed_date = datetime.strptime(parameters["date"], "%Y-%m-%d")
                    
                    # Force current year if wrong year was extracted
                    if parsed_date.year != current_year:
                        corrected_date = parsed_date.replace(year=current_year)
                        parameters["date"] = corrected_date.strftime("%Y-%m-%d")
                        print(f"⚠️ Corrected year: {parsed_date.year} → {current_year}")
                        print(f"✓ Final date: {parameters['date']}")
                except ValueError:
                    print(f"⚠️ Could not parse date: {parameters['date']}")
                    pass  # If parsing fails, keep original
            
            return parameters
            
        except json.JSONDecodeError as e:
            print(f"JSON decode error: {e}")
            print(f"Raw response: {response.text if 'response' in locals() else 'No response'}")
            return {
                "intent": "need_more_info",
                "vehicle_type": None,
                "date": None,
                "missing_info": ["vehicle_type", "date"]
            }
        except Exception as e:
            print(f"Error in parameter extraction: {e}")
            return {
                "intent": "general_question",
                "vehicle_type": None,
                "date": None,
                "missing_info": []
            }
    
    async def generate_response(self, user_message: str, context_data: dict = None):
        """Generate natural language response using Gemini with RAG context"""
        
        system_context = self.create_system_context(context_data)
        
        # Check if this is a greeting or goodbye intent
        intent = context_data.get("intent") if context_data else None
        
        if intent == "greeting":
            # Special prompt for greetings
            prompt = f"""{system_context}

Customer: {user_message}

The customer has greeted you. Respond warmly and professionally. Introduce yourself as an assistant for the automobile service center and offer to help them check appointment availability.

Keep your greeting natural and brief (1-2 sentences). Don't immediately ask for vehicle type or date unless the customer's message also mentions needing an appointment.

Response:"""
        
        elif intent == "goodbye":
            # Special prompt for goodbyes
            prompt = f"""{system_context}

Customer: {user_message}

The customer is saying goodbye or thanking you. Respond politely and professionally. Wish them well.

Keep your response brief and warm (1-2 sentences).

Response:"""
        
        else:
            # Regular appointment handling prompt
            prompt = f"""{system_context}

Customer: {user_message}

Based on the context and data provided, generate a helpful, conversational response.

Guidelines:
- Be friendly and professional
- If slots are available, present them clearly with times
- If asking for information, be polite and specific
- Never mention employee IDs, names, or technical details
- Keep responses concise but informative
- If no slots available, suggest alternative dates or offer to check another time
- When greeting back, be natural and warm

Response:"""

        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            print(f"Error generating response: {e}")
            return "I apologize, but I'm having trouble processing your request. Could you please rephrase that?"

# Create global instance
chatbot_orchestrator = ChatBotOrchestrator()


async def ask_gemini(prompt: str) -> str:
    """Simple wrapper for general Gemini queries"""
    try:
        model = genai.GenerativeModel(MODEL_NAME)
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error: {str(e)}"