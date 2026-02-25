from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
import httpx
from typing import Any, Dict
import time
import logging
from datetime import datetime
from auth import get_current_user, require_role, create_token, authenticate_user, verify_token

# ==================== Configuration ====================
SERVICES = {
    "student": "http://localhost:8001",
    "course": "http://localhost:8002"
}

# ==================== Logging ====================
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="API Gateway", version="2.0.0")

# ==================== Request Logging ====================
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    logger.info(f"Request: {request.method} {request.url.path}")
    response = await call_next(request)
    process_time = time.time() - start_time
    logger.info(f"Response: {response.status_code} (took {process_time:.3f}s)")
    return response

# ==================== Forward Request ====================
async def forward_request(service: str, path: str, method: str, **kwargs) -> Any:
    if service not in SERVICES:
        return JSONResponse(
            status_code=404,
            content={"detail": f"Service '{service}' not found"}
        )
    
    url = f"{SERVICES[service]}{path}"
    logger.info(f"Forwarding {method} request to {url}")
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.request(method, url, **kwargs)
            content = response.json() if response.text else None
            return JSONResponse(content=content, status_code=response.status_code)
    
    except httpx.ConnectError as e:
        logger.error(f"Connection error to {service}: {str(e)}")
        return JSONResponse(
            status_code=503,
            content={"detail": f"Service '{service}' is unavailable. Please make sure it's running on port {SERVICES[service].split(':')[-1]}"}
        )
    except httpx.TimeoutException:
        logger.error(f"Timeout connecting to {service}")
        return JSONResponse(
            status_code=504,
            content={"detail": f"Service '{service}' timed out"}
        )
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={"detail": f"Gateway error: {str(e)}"}
        )

# ==================== Public Endpoints ====================
@app.get("/")
def read_root():
    return {
        "message": "API Gateway is running",
        "available_services": list(SERVICES.keys()),
        "instructions": "Make sure student-service runs on port 8001 and course-service on port 8002"
    }

@app.post("/auth/login")
async def login(username: str, password: str):
    user = authenticate_user(username, password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_token(user["username"], user["role"])
    logger.info(f"User {username} logged in with role: {user['role']}")
    return {
        "access_token": token, 
        "token_type": "bearer", 
        "username": user["username"],
        "role": user["role"]
    }

@app.get("/gateway/health")
async def health_check():
    """Check health of all services"""
    health_status = {}
    
    for service_name, service_url in SERVICES.items():
        try:
            async with httpx.AsyncClient(timeout=2.0) as client:
                response = await client.get(f"{service_url}/")
                health_status[service_name] = {
                    "status": "healthy" if response.status_code == 200 else "unhealthy",
                    "url": service_url
                }
        except:
            health_status[service_name] = {
                "status": "unhealthy",
                "url": service_url,
                "error": "Service not running"
            }
    
    return {
        "gateway": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": health_status
    }

# ==================== Protected Student Routes ====================
@app.get("/gateway/students")
async def get_all_students(current_user: Dict[str, Any] = Depends(get_current_user)):
    """Any authenticated user"""
    logger.info(f"User {current_user.get('sub')} with role {current_user.get('role')} accessed GET all students")
    return await forward_request("student", "/api/students", "GET")

@app.get("/gateway/students/{student_id}")
async def get_student(student_id: int, current_user: Dict[str, Any] = Depends(get_current_user)):
    """Any authenticated user"""
    logger.info(f"User {current_user.get('sub')} with role {current_user.get('role')} accessed GET student {student_id}")
    return await forward_request("student", f"/api/students/{student_id}", "GET")

@app.post("/gateway/students")
async def create_student(request: Request, current_user: Dict[str, Any] = Depends(get_current_user)):
    """Any authenticated user"""
    logger.info(f"User {current_user.get('sub')} with role {current_user.get('role')} creating a student")
    body = await request.json()
    return await forward_request("student", "/api/students", "POST", json=body)

@app.put("/gateway/students/{student_id}")
async def update_student(student_id: int, request: Request, current_user: Dict[str, Any] = Depends(get_current_user)):
    """Any authenticated user"""
    logger.info(f"User {current_user.get('sub')} with role {current_user.get('role')} updating student {student_id}")
    body = await request.json()
    return await forward_request("student", f"/api/students/{student_id}", "PUT", json=body)

@app.delete("/gateway/students/{student_id}")
async def delete_student(student_id: int, current_user: Dict[str, Any] = Depends(require_role("admin"))):
    """Admin only - This WILL return 403 for non-admin"""
    logger.info(f"User {current_user.get('sub')} with role {current_user.get('role')} attempting to delete student {student_id}")
    return await forward_request("student", f"/api/students/{student_id}", "DELETE")

# ==================== Protected Course Routes ====================
@app.get("/gateway/courses")
async def get_all_courses(current_user: Dict[str, Any] = Depends(get_current_user)):
    """Any authenticated user"""
    logger.info(f"User {current_user.get('sub')} with role {current_user.get('role')} accessed GET all courses")
    return await forward_request("course", "/api/courses", "GET")

@app.get("/gateway/courses/{course_id}")
async def get_course(course_id: int, current_user: Dict[str, Any] = Depends(get_current_user)):
    """Any authenticated user"""
    logger.info(f"User {current_user.get('sub')} with role {current_user.get('role')} accessed GET course {course_id}")
    return await forward_request("course", f"/api/courses/{course_id}", "GET")

@app.post("/gateway/courses")
async def create_course(request: Request, current_user: Dict[str, Any] = Depends(require_role("teacher"))):
    """Teacher only - This WILL return 403 for non-teacher"""
    logger.info(f"User {current_user.get('sub')} with role {current_user.get('role')} attempting to create a course")
    
    # Double-check role (extra safety)
    if current_user.get("role") != "teacher":
        raise HTTPException(
            status_code=403, 
            detail=f"Teacher role required. Your role: {current_user.get('role')}"
        )
    
    body = await request.json()
    return await forward_request("course", "/api/courses", "POST", json=body)

@app.put("/gateway/courses/{course_id}")
async def update_course(course_id: int, request: Request, current_user: Dict[str, Any] = Depends(require_role("teacher"))):
    """Teacher only"""
    logger.info(f"User {current_user.get('sub')} with role {current_user.get('role')} updating course {course_id}")
    body = await request.json()
    return await forward_request("course", f"/api/courses/{course_id}", "PUT", json=body)

@app.delete("/gateway/courses/{course_id}")
async def delete_course(course_id: int, current_user: Dict[str, Any] = Depends(require_role("admin"))):
    """Admin only"""
    logger.info(f"User {current_user.get('sub')} with role {current_user.get('role')} deleting course {course_id}")
    return await forward_request("course", f"/api/courses/{course_id}", "DELETE")

# ==================== Test Routes ====================
@app.get("/gateway/protected")
async def protected_route(current_user: Dict[str, Any] = Depends(get_current_user)):
    return {
        "message": "Access granted", 
        "user": current_user.get("sub"), 
        "role": current_user.get("role")
    }

@app.get("/gateway/admin")
async def admin_route(current_user: Dict[str, Any] = Depends(require_role("admin"))):
    """Admin only"""
    logger.info(f"User {current_user.get('sub')} with role {current_user.get('role')} accessed admin route")
    return {
        "message": "Admin access granted", 
        "user": current_user.get("sub"),
        "role": current_user.get("role")
    }

# ==================== Error Handlers ====================
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    logger.error(f"HTTP error: {exc.detail} (status: {exc.status_code})")
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.error(f"Validation error: {exc.errors()}")
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors()}
    )