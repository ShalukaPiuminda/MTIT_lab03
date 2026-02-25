from pydantic import BaseModel, EmailStr, Field
from typing import Optional

class Student(BaseModel):
    id: int
    name: str = Field(..., min_length=2, max_length=50)
    age: int = Field(..., gt=0, lt=150)
    email: EmailStr
    course: str = Field(..., min_length=2)

class StudentCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    age: int = Field(..., gt=0, lt=150)
    email: EmailStr
    course: str = Field(..., min_length=2)

class StudentUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=50)
    age: Optional[int] = Field(None, gt=0, lt=150)
    email: Optional[EmailStr] = None
    course: Optional[str] = Field(None, min_length=2)