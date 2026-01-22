from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str 

class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    cv_path: Optional[str] = None
    photo_path: Optional[str] = None
    
    class Config:
        from_attributes = True

class InterviewCreate(BaseModel):
    job_description: str

class InterviewResponse(BaseModel):
    id: int
    user_id: int
    job_description: str
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class QuestionResponse(BaseModel):
    id: int
    interview_id: int
    question_text: str
    question_type: str
    
    class Config:
        from_attributes = True

class AnswerCreate(BaseModel):
    question_id: int
    answer_text: Optional[str] = None

class AnswerResponse(BaseModel):
    id: int
    question_id: int
    answer_text: str
    score: float
    feedback: str
    face_verified: bool
    
    class Config:
        from_attributes = True

class ReportResponse(BaseModel):
    report: Dict[str, Any]

