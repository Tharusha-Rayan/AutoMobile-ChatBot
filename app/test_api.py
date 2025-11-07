# """
# Test script for the Appointment Chatbot API
# Run this after starting the FastAPI server to test functionality
# """

# import requests
# import json

# BASE_URL = "http://localhost:8000"

# def print_response(response):
#     """Pretty print API response"""
#     print(f"Status Code: {response.status_code}")
#     print(f"Response: {json.dumps(response.json(), indent=2)}\n")

# def test_health():
#     """Test health endpoint"""
#     print("=" * 50)
#     print("Testing Health Check...")
#     print("=" * 50)
#     response = requests.get(f"{BASE_URL}/health")
#     print_response(response)

# def test_vehicle_types():
#     """Test vehicle types endpoint"""
#     print("=" * 50)
#     print("Testing Vehicle Types Endpoint...")
#     print("=" * 50)
#     response = requests.get(f"{BASE_URL}/api/vehicle-types")
#     print_response(response)

# def test_chat(message, session_id="test_session"):
#     """Test chat endpoint"""
#     print("=" * 50)
#     print(f"Testing Chat: '{message}'")
#     print("=" * 50)
    
#     payload = {
#         "message": message,
#         "session_id": session_id
#     }
    
#     response = requests.post(
#         f"{BASE_URL}/api/chat/",
#         json=payload,
#         headers={"Content-Type": "application/json"}
#     )
#     print_response(response)
#     return response.json()

# def run_conversation_test():
#     """Test a full conversation flow"""
#     print("\n" + "=" * 50)
#     print("RUNNING FULL CONVERSATION TEST")
#     print("=" * 50 + "\n")
    
#     session_id = "conversation_test"
    
#     # Test 1: Incomplete request
#     print("Test 1: User asks without vehicle type or date")
#     test_chat("I need to book an appointment", session_id)
#     input("Press Enter to continue...")
    
#     # Test 2: Provide vehicle type
#     print("\nTest 2: User provides vehicle type")
#     test_chat("It's a car", session_id)
#     input("Press Enter to continue...")
    
#     # Test 3: Provide date
#     print("\nTest 3: User provides date")
#     test_chat("Tomorrow would be good", session_id)
#     input("Press Enter to continue...")
    
#     # Test 4: Complete request in one message
#     print("\nTest 4: Complete request in one message")
#     test_chat("Check availability for my van today", session_id)
#     input("Press Enter to continue...")
    
#     # Test 5: Specific date
#     print("\nTest 5: Request with specific date")
#     test_chat("Do you have slots for SUV on 2025-11-10?", session_id)

# def run_all_tests():
#     """Run all tests"""
#     try:
#         # Basic tests
#         test_health()
#         input("Press Enter to continue...")
        
#         test_vehicle_types()
#         input("Press Enter to continue...")
        
#         # Chat tests
#         test_chat("Hello! What can you do?")
#         input("Press Enter to continue...")
        
#         test_chat("Check slots for my car today")
#         input("Press Enter to continue...")
        
#         # Conversation test
#         run_conversation_test()
        
#         print("\n" + "=" * 50)
#         print("ALL TESTS COMPLETED!")
#         print("=" * 50)
        
#     except requests.exceptions.ConnectionError:
#         print("❌ Error: Could not connect to the API server.")
#         print("Make sure the FastAPI server is running:")
#         print("  uvicorn main:app --reload --port 8000")
#     except Exception as e:
#         print(f"❌ Error: {str(e)}")

# if __name__ == "__main__":
#     print("\n🤖 Appointment Chatbot API Test Suite\n")
#     print("Make sure the FastAPI server is running before testing!")
#     print("Start server with: uvicorn main:app --reload --port 8000\n")
    
#     input("Press Enter to start tests...")
#     run_all_tests()