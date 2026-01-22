# Project Structure

## Backend (`/backend`)

```
backend/
├── main.py                 # FastAPI application entry point
├── database.py             # Database configuration
├── models.py               # SQLAlchemy models
├── schemas.py              # Pydantic schemas
├── auth.py                 # Authentication utilities
├── requirements.txt        # Python dependencies
├── run.py                  # Server startup script
└── services/
    ├── __init__.py
    ├── cv_service.py       # CV parsing and extraction
    ├── llm_service.py      # OpenRouter LLM integration
    ├── monitoring_service.py # Face verification & audio transcription
    └── report_service.py   # Report generation & email
```

## Frontend (`/frontend`)

```
frontend/
├── src/
│   ├── App.tsx            # Main app component with routing
│   ├── main.tsx           # React entry point
│   ├── index.css          # Global styles
│   ├── contexts/
│   │   └── AuthContext.tsx # Authentication context
│   ├── components/
│   │   └── ProtectedRoute.tsx # Route protection
│   └── pages/
│       ├── Login.tsx      # Login page
│       ├── Register.tsx   # Registration page
│       ├── CVUpload.tsx   # CV upload page
│       ├── Profile.tsx    # Profile setup page
│       └── Interview.tsx  # Interview interface
├── package.json           # Node dependencies
├── vite.config.ts        # Vite configuration
├── tailwind.config.js    # Tailwind CSS configuration
└── tsconfig.json         # TypeScript configuration
```

## Key Features Implementation

### Authentication Flow
- JWT-based authentication
- Protected routes
- Session management

### CV Processing
- PDF parsing using PyPDF2 and pdfplumber
- Skill extraction
- Experience and education parsing

### Interview Flow
1. User uploads CV → Backend extracts data
2. User completes profile → Photo and ID stored
3. Interview created → Questions generated via LLM
4. User answers questions → Real-time evaluation
5. Interview completed → Report generated and emailed

### Monitoring
- **Video**: Frame capture every 5 seconds
- **Face Verification**: ArcFace comparison with reference photo
- **Audio**: Whisper transcription for voice answers

### LLM Integration
- **Question Generation**: Based on CV + Job Description
- **Answer Evaluation**: Score (0-10) + Feedback
- **Report Analysis**: Strengths, weaknesses, recommendation

## Database Schema

- **users**: User accounts, CV data, photos
- **interviews**: Interview sessions, job descriptions, reports
- **questions**: Generated interview questions
- **answers**: User answers with scores and feedback

## API Endpoints

### Public
- `POST /register` - User registration
- `POST /token` - User login

### Protected (Requires Auth Token)
- `GET /me` - Current user info
- `POST /upload-cv` - Upload CV
- `POST /update-profile` - Update profile
- `POST /create-interview` - Create interview
- `GET /interview/{id}/questions` - Get questions
- `POST /interview/{id}/answer` - Submit answer
- `POST /interview/{id}/complete` - Complete interview
- `GET /interview/{id}/report` - Get report

