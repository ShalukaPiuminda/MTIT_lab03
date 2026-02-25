# course-service/models.py
from pydantic import BaseModel
from typing import Optional, List

class Course(BaseModel):
    id: int
    name: str
    code: str
    credits: int
    instructor: str
    department: str
    semester: Optional[int] = None

class CourseCreate(BaseModel):
    name: str
    code: str
    credits: int
    instructor: str
    department: str
    semester: Optional[int] = None

class CourseUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    credits: Optional[int] = None
    instructor: Optional[str] = None
    department: Optional[str] = None
    semester: Optional[int] = None