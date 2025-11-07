<!-- # Automobile Service Appointment Chatbot - FastAPI Backend

A RAG-based (Retrieval-Augmented Generation) chatbot that uses Gemini LLM to intelligently check appointment availability, considering employee leaves, existing bookings, and service requirements.

## 🔧 Key Features

- **Intelligent Parameter Extraction**: Uses Gemini to extract date, vehicle type, and preferences from natural language
- **RAG Architecture**: Retrieves relevant data from PostgreSQL and generates contextual responses
- **Smart Availability Checking**: 
  - Considers full-day and half-day employee leaves
  - Checks existing appointment bookings
  - Calculates required employees based on vehicle type
  - Returns available time slots without exposing employee details
- **Conversational Flow**: Maintains context and asks for missing information naturally
- **CORS Enabled**: Ready to integrate with React frontend

## 📋 Prerequisites

- Python 3.9+
- PostgreSQL database (running)
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))

## 🚀 Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Update `.env` file with your credentials:

```env
DATABASE_URL=postgresql://username:password@localhost:5432/your_database
GEMINI_API_KEY=your_gemini_api_key_here
BUSINESS_START_HOUR=9
BUSINESS_END_HOUR=18
DEFAULT_SLOT_DURATION=60
```

### 3. Test Database Connection

```bash
python database.py
```

You should see: `✓ Database connection successful`

### 4. Run the Server

```bash
# Development mode with auto-reload
uvicorn main:app --reload --port 8000

# Production mode
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

Server will start at: `http://localhost:8000`

API docs available at: `http://localhost:8000/docs`

## 📡 API Endpoints

### Chat Endpoint
```http
POST /api/chat/
Content-Type: application/json

{
  "message": "I need to book an appointment for my car tomorrow",
  "session_id": "user123"
}
```

**Response:**
```json
{
  "response": "I found 5 available slots for your car tomorrow. Here are the available times:\n- 09:00-10:00\n- 10:00-11:00\n- 14:00-15:00\n- 15:00-16:00\n- 16:00-17:00",
  "status": "success",
  "data": {
    "available_slots": [
      {"start": "09:00", "end": "10:00", "available_employees": 5, "required_employees": 2},
      {"start": "10:00", "end": "11:00", "available_employees": 4, "required_employees": 2}
    ],
    "total_slots": 5,
    "date": "2025-11-07",
    "vehicle_type": "CAR"
  }
}
```

### Other Endpoints
- `GET /` - API info
- `GET /health` - Health check
- `GET /api/vehicle-types` - Get available vehicle types
- `DELETE /api/chat/session/{session_id}` - Clear conversation history

## 🧪 Testing the Chatbot

### Example Conversations

1. **Basic availability check:**
```
User: "Do you have any available slots for my car today?"
Bot: "Let me check the available slots for your car today..." [Returns available times]
```

2. **Conversational with missing info:**
```
User: "I need to book an appointment"
Bot: "I'd be happy to help! What type of vehicle do you have? (CAR, VAN, TRUCK, or SUV)"
User: "It's a van"
Bot: "Great! When would you like to schedule the appointment?"
User: "Tomorrow"
Bot: "Perfect! Here are the available slots for your van tomorrow..."
```

3. **With date and vehicle type:**
```
User: "Check availability for SUV on 2025-11-10"
Bot: [Returns available slots]
```

## 🔗 React Frontend Integration

### Example React Component

```jsx
import React, { useState } from 'react';
import axios from 'axios';

function ChatBot() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [sessionId] = useState(`user_${Date.now()}`);

  const sendMessage = async () => {
    if (!input.trim()) return;

    // Add user message to UI
    const userMessage = { role: 'user', content: input };
    setMessages([...messages, userMessage]);

    try {
      // Call FastAPI backend
      const response = await axios.post('http://localhost:8000/api/chat/', {
        message: input,
        session_id: sessionId
      });

      // Add bot response to UI
      const botMessage = { 
        role: 'bot', 
        content: response.data.response,
        data: response.data.data
      };
      setMessages([...messages, userMessage, botMessage]);
      setInput('');

    } catch (error) {
      console.error('Error:', error);
      const errorMessage = { 
        role: 'bot', 
        content: 'Sorry, I encountered an error. Please try again.' 
      };
      setMessages([...messages, userMessage, errorMessage]);
    }
  };

  return (
    <div className="chatbot">
      <div className="messages">
        {messages.map((msg, idx) => (
          <div key={idx} className={`message ${msg.role}`}>
            {msg.content}
            {msg.data?.available_slots && (
              <div className="slots">
                {msg.data.available_slots.map((slot, i) => (
                  <button key={i} className="slot-button">
                    {slot.start} - {slot.end}
                  </button>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
      <div className="input-area">
        <input 
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
          placeholder="Ask about appointment availability..."
        />
        <button onClick={sendMessage}>Send</button>
      </div>
    </div>
  );
}

export default ChatBot;
```

### Axios Setup (src/api/axios.js)

```javascript
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000',
  headers: {
    'Content-Type': 'application/json',
  },
});

export default api;
```

## 🗄️ Database Schema

Your existing database should have these tables:

- **employees**: Employee records
- **leaves**: Employee leave records (leave_date, leave_type, leave_status)
- **appointments**: Appointment bookings (appointment_date, appointment_start_time, appointment_end_time)
- **"services and modifications"**: Service definitions (vehicle_type, required_employee_count)
- **"appointment jobs"**: Links appointments to services
- **"job assignments"**: Links employees to appointment jobs

## 🎯 How RAG Works Here

1. **User Input** → User sends natural language message
2. **Parameter Extraction** → Gemini extracts date, vehicle type, preferences
3. **Data Retrieval** → Query PostgreSQL for:
   - Employee availability (considering leaves)
   - Existing appointments
   - Required staff for vehicle type
4. **Context Building** → Combine retrieved data into context
5. **Response Generation** → Gemini generates natural language response using context
6. **Return to User** → Send formatted response with available slots

## 🔒 Security Notes

- Never expose `.env` file in production
- Use environment-specific configuration
- Implement rate limiting for API endpoints
- Add authentication for production use
- Sanitize user inputs
- Use HTTPS in production

## 🐛 Troubleshooting

### Database Connection Error
```bash
# Test connection
python database.py

# Check if PostgreSQL is running
sudo systemctl status postgresql
```

### Gemini API Error
- Verify API key is correct in `.env`
- Check API quota at [Google AI Studio](https://makersuite.google.com/)
- Ensure `google-generativeai` is installed

### CORS Error from React
- Update `allow_origins` in `main.py` with your React URL
- Check if FastAPI server is running

## 📝 Development Tips

- Use `http://localhost:8000/docs` for interactive API testing
- Enable SQL logging: Set `echo=True` in `database.py` engine configuration
- Check logs for parameter extraction: Look for "Extracted parameters" in console
- Test with various date formats: "today", "tomorrow", "2025-11-10"

## 🚀 Next Steps

1. Add user authentication and session management
2. Implement appointment booking functionality
3. Add notification system for confirmed appointments
4. Create admin dashboard for monitoring
5. Add more vehicle types and service options
6. Implement caching for frequently asked queries

## 📧 Support

For issues related to:
- FastAPI: Check [FastAPI docs](https://fastapi.tiangolo.com/)
- Gemini API: Check [Google AI docs](https://ai.google.dev/docs)
- PostgreSQL: Check [PostgreSQL docs](https://www.postgresql.org/docs/) -->