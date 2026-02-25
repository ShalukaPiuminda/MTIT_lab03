import requests
import json
import time

# Configuration
GATEWAY_URL = "http://localhost:8000"
STUDENT_SERVICE_URL = "http://localhost:8001"
COURSE_SERVICE_URL = "http://localhost:8002"

def print_separator(title):
    print("\n" + "="*60)
    print(f" {title}")
    print("="*60)

def test_endpoint(name, method, url, expected_status=None, json_data=None):
    """Test a single endpoint and print result"""
    print(f"\n▶ Testing: {name}")
    print(f"  {method} {url}")
    
    try:
        if method.upper() == "GET":
            response = requests.get(url)
        elif method.upper() == "POST":
            response = requests.post(url, json=json_data)
        elif method.upper() == "PUT":
            response = requests.put(url, json=json_data)
        elif method.upper() == "DELETE":
            response = requests.delete(url)
        
        print(f"  Status: {response.status_code}")
        
        if expected_status:
            if response.status_code == expected_status:
                print("  ✅ Correct status code")
            else:
                print(f"  ❌ Wrong status code. Expected: {expected_status}")
        
        if response.text:
            try:
                data = response.json()
                print(f"  Response: {json.dumps(data, indent=2)[:200]}...")
            except:
                print(f"  Response: {response.text[:100]}")
        
        return response
    except Exception as e:
        print(f"  ❌ Error: {str(e)}")
        return None

def verify_all_components():
    """Complete verification of all components"""
    
    print_separator("PART 1: SERVICE AVAILABILITY CHECK")
    
    # Check if services are running
    services = [
        ("Gateway", GATEWAY_URL),
        ("Student Service", STUDENT_SERVICE_URL),
        ("Course Service", COURSE_SERVICE_URL)
    ]
    
    for name, url in services:
        try:
            response = requests.get(f"{url}/", timeout=2)
            print(f"✅ {name} is running on {url}")
        except:
            print(f"❌ {name} is NOT running on {url}")
    
    print_separator("PART 2: STUDENT SERVICE DIRECT ACCESS")
    
    # Test student service directly
    test_endpoint("Root endpoint", "GET", f"{STUDENT_SERVICE_URL}/", 200)
    test_endpoint("Get all students", "GET", f"{STUDENT_SERVICE_URL}/api/students", 200)
    test_endpoint("Get student ID 1", "GET", f"{STUDENT_SERVICE_URL}/api/students/1", 200)
    test_endpoint("Get invalid student", "GET", f"{STUDENT_SERVICE_URL}/api/students/999", 404)
    
    print_separator("PART 3: GATEWAY BASIC FUNCTIONS")
    
    # Test gateway basic functions
    test_endpoint("Gateway root", "GET", f"{GATEWAY_URL}/", 200)
    test_endpoint("Gateway health", "GET", f"{GATEWAY_URL}/gateway/health", 200)
    
    print_separator("PART 4: GATEWAY STUDENT ROUTES")
    
    # Test student routes through gateway
    test_endpoint("Get all students via gateway", "GET", f"{GATEWAY_URL}/gateway/students", 200)
    test_endpoint("Get student ID 1 via gateway", "GET", f"{GATEWAY_URL}/gateway/students/1", 200)
    
    print_separator("PART 5: CRUD OPERATIONS TEST")
    
    # Create a new student
    new_student = {
        "name": "Test Student",
        "age": 25,
        "email": "test@example.com",
        "course": "Testing"
    }
    
    response = test_endpoint("Create student", "POST", 
                            f"{GATEWAY_URL}/gateway/students", 201, new_student)
    
    if response and response.status_code == 201:
        student_id = response.json()["id"]
        print(f"✅ Created student with ID: {student_id}")
        
        # Update the student
        update_data = {"name": "Updated Test Student"}
        test_endpoint("Update student", "PUT", 
                     f"{GATEWAY_URL}/gateway/students/{student_id}", 200, update_data)
        
        # Delete the student
        test_endpoint("Delete student", "DELETE", 
                     f"{GATEWAY_URL}/gateway/students/{student_id}", 204)
        
        # Verify deletion
        test_endpoint("Verify deletion", "GET", 
                     f"{GATEWAY_URL}/gateway/students/{student_id}", 404)
    
    print_separator("PART 6: COURSE SERVICE (Activity 1)")
    
    # Test course service if available
    try:
        requests.get(f"{COURSE_SERVICE_URL}/", timeout=1)
        print("✅ Course service detected")
        test_endpoint("Get all courses via gateway", "GET", f"{GATEWAY_URL}/gateway/courses", 200)
        
        new_course = {
            "name": "Python Programming",
            "code": "PY401",
            "credits": 4,
            "instructor": "Dr. Python"
        }
        test_endpoint("Create course", "POST", f"{GATEWAY_URL}/gateway/courses", 201, new_course)
    except:
        print("⚠ Course service not running (skip if not implemented yet)")
    
    print_separator("PART 7: ERROR HANDLING (Activity 4)")
    
    # Test error scenarios
    test_endpoint("Non-existent service", "GET", f"{GATEWAY_URL}/gateway/invalid", 404)
    test_endpoint("Invalid student ID", "GET", f"{GATEWAY_URL}/gateway/students/abc", 422)
    
    # Test invalid data
    invalid_student = {
        "name": "Test",
        "age": "invalid",
        "email": "not-an-email",
        "course": "Test"
    }
    test_endpoint("Invalid data", "POST", f"{GATEWAY_URL}/gateway/students", 422, invalid_student)
    
    print_separator("PART 8: LOGGING VERIFICATION (Activity 3)")
    
    print("Check your gateway terminal - you should see logs like:")
    print('  "Incoming Request: GET /gateway/students"')
    print('  "Response: 200 (took 0.123s)"')
    print('  "Forwarding to student: GET http://localhost:8001/api/students"')
    
    print_separator("VERIFICATION COMPLETE")
    print("\n✅ If all tests passed, your microservices architecture is working correctly!")
    print("📝 Check the checklist below for detailed results:")

def create_checklist():
    """Create a verification checklist"""
    checklist = [
        "Virtual environment activated",
        "All packages installed (pip install -r requirements.txt)",
        "Student service running on port 8001",
        "Gateway running on port 8000",
        "Course service running on port 8002 (optional)",
        "Student service root endpoint accessible",
        "Student service API docs available (http://localhost:8001/docs)",
        "Gateway root endpoint accessible",
        "Gateway health check shows all services healthy",
        "GET all students via gateway works",
        "GET single student via gateway works",
        "POST create student via gateway works",
        "PUT update student via gateway works",
        "DELETE student via gateway works",
        "Error handling returns proper status codes",
        "Request logging appears in gateway terminal"
    ]
    
    print("\n" + "="*60)
    print(" VERIFICATION CHECKLIST")
    print("="*60)
    for i, item in enumerate(checklist, 1):
        print(f"  {i}. [ ] {item}")
    print("="*60)

if __name__ == "__main__":
    verify_all_components()
    create_checklist()