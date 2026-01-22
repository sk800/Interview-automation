from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import Optional, List
import os
from dotenv import load_dotenv
from pydantic import BaseModel,EmailStr
from database import SessionLocal, engine, Base
from models import User, Interview, Question, Answer
from schemas import UserCreate, UserResponse, InterviewCreate, InterviewResponse, QuestionResponse, AnswerCreate, AnswerResponse, ReportResponse
from auth import get_current_user, create_access_token, verify_password, get_password_hash
from services.cv_service import process_cv
from services.llm_service import generate_questions, evaluate_answer
from services.monitoring_service import verify_face, process_audio
from services.report_service import generate_report, send_email_to_hr

load_dotenv()

Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Interview Platform", version="1.0.0")

@app.get("/")
async def root():
    return {"message": "AI Interview Platform API", "status": "running"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://localhost:8002"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/register", response_model=UserResponse)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user"""
    # Check if user already exists
    db_user = db.query(User).filter(User.email == user_data.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user
    hashed_password = get_password_hash(user_data.password)
    db_user = User(
        email=user_data.email,
        hashed_password=hashed_password,
        full_name=user_data.full_name
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.post("/token")
async def login(login_request: LoginRequest, db: Session = Depends(get_db)):
    """Login and get access token"""
    email = login_request.email
    password = login_request.password
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    
    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/upload-cv")
async def upload_cv(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload CV and extract information"""
    # Save CV file
    upload_dir = os.getenv("UPLOAD_DIR", "./uploads")
    os.makedirs(upload_dir, exist_ok=True)
    cv_path = os.path.join(upload_dir, f"{current_user.id}_cv.pdf")
    
    with open(cv_path, "wb") as f:
        content = await file.read()
        f.write(content)
    
    # Process CV and extract information
    cv_data = await process_cv(cv_path)
    
    # Update user with CV data
    current_user.cv_path = cv_path
    current_user.cv_data = cv_data
    db.commit()
    
    return {"message": "CV uploaded successfully", "cv_data": cv_data}

@app.post("/update-profile")
async def update_profile(
    photo: UploadFile = File(...),
    id_document: Optional[UploadFile] = File(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update user profile with photo and ID"""
    upload_dir = os.getenv("UPLOAD_DIR", "./uploads")
    os.makedirs(upload_dir, exist_ok=True)
    
    # Save photo
    photo_path = os.path.join(upload_dir, f"{current_user.id}_photo.jpg")
    with open(photo_path, "wb") as f:
        content = await photo.read()
        f.write(content)
    
    # Save ID if provided
    id_path = None
    if id_document:
        id_path = os.path.join(upload_dir, f"{current_user.id}_id.jpg")
        with open(id_path, "wb") as f:
            content = await id_document.read()
            f.write(content)
    
    # Update user
    current_user.photo_path = photo_path
    current_user.id_path = id_path
    db.commit()
    
    return {"message": "Profile updated successfully"}

@app.post("/create-interview", response_model=InterviewResponse)
async def create_interview(
    job_description: str = Form(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new interview session"""
    if not current_user.cv_data:
        raise HTTPException(status_code=400, detail="Please upload your CV first")
    
    # Generate questions using LLM
    questions_data = await generate_questions(current_user.cv_data, job_description)
    
    # Create interview
    interview = Interview(
        user_id=current_user.id,
        job_description=job_description,
        status="in_progress"
    )
    db.add(interview)
    db.flush()
    
    # Create questions
    for q_data in questions_data:
        question = Question(
            interview_id=interview.id,
            question_text=q_data["question"],
            question_type=q_data.get("type", "text")
        )
        db.add(question)
    
    db.commit()
    db.refresh(interview)
    
    return interview

@app.get("/interview/{interview_id}/questions", response_model=List[QuestionResponse])
async def get_questions(
    interview_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all questions for an interview"""
    interview = db.query(Interview).filter(
        Interview.id == interview_id,
        Interview.user_id == current_user.id
    ).first()
    
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")
    
    questions = db.query(Question).filter(Question.interview_id == interview_id).all()
    return questions

@app.post("/interview/{interview_id}/answer", response_model=AnswerResponse)
async def submit_answer(
    interview_id: int,
    question_id: int = Form(...),
    answer_text: Optional[str] = Form(None),
    audio_file: Optional[UploadFile] = File(None),
    video_file: Optional[UploadFile] = File(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Submit an answer to a question"""
    interview = db.query(Interview).filter(
        Interview.id == interview_id,
        Interview.user_id == current_user.id
    ).first()
    
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")
    
    question = db.query(Question).filter(Question.id == question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    
    # Process audio if provided
    final_answer_text = answer_text
    if audio_file:
        audio_text = await process_audio(audio_file)
        final_answer_text = audio_text if not answer_text else f"{answer_text} {audio_text}"
    
    # Verify face if video provided
    face_verified = True
    if video_file and current_user.photo_path:
        face_verified = await verify_face(video_file, current_user.photo_path)
    
    # Evaluate answer using LLM
    evaluation = await evaluate_answer(question.question_text, final_answer_text)
    
    # Create answer
    answer = Answer(
        question_id=question_id,
        answer_text=final_answer_text,
        score=evaluation["score"],
        feedback=evaluation["feedback"],
        face_verified=face_verified
    )
    db.add(answer)
    db.commit()
    db.refresh(answer)
    
    return answer

@app.post("/interview/{interview_id}/complete")
async def complete_interview(
    interview_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Complete interview and generate report"""
    interview = db.query(Interview).filter(
        Interview.id == interview_id,
        Interview.user_id == current_user.id
    ).first()
    
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")
    
    # Get all answers
    questions = db.query(Question).filter(Question.interview_id == interview_id).all()
    answers = []
    for question in questions:
        answer = db.query(Answer).filter(Answer.question_id == question.id).first()
        if answer:
            answers.append({
                "question": question.question_text,
                "answer": answer.answer_text,
                "score": answer.score,
                "feedback": answer.feedback
            })
    
    # Generate report
    report = await generate_report(current_user, interview, answers)
    
    # Update interview status
    interview.status = "completed"
    interview.report = report
    db.commit()
    
    # Send email to HR
    await send_email_to_hr(current_user, interview, report)
    
    return {"message": "Interview completed", "report": report}

@app.get("/interview/{interview_id}/report", response_model=ReportResponse)
async def get_report(
    interview_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get interview report"""
    interview = db.query(Interview).filter(
        Interview.id == interview_id,
        Interview.user_id == current_user.id
    ).first()
    
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")
    
    if interview.status != "completed":
        raise HTTPException(status_code=400, detail="Interview not completed yet")
    
    return {"report": interview.report}

@app.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return current_user

