# AI Interview Automation Platform

A comprehensive AI-powered interview platform that automates the interview process with live video/audio monitoring, CV-based question generation, and automated evaluation.

## Features

- **User Authentication**: Secure login and registration system
- **CV Upload**: Upload and parse CV to extract candidate information
- **Profile Management**: Upload photo and ID for identity verification
- **AI-Powered Questions**: Generate interview questions based on CV and job description using LLM
- **Live Monitoring**: Real-time video and audio monitoring during interview
- **Face Verification**: ArcFace-based face recognition to verify candidate identity
- **Voice Transcription**: Whisper-based speech-to-text for audio answers
- **Automated Evaluation**: LLM-based answer evaluation with scoring (0-10)
- **Performance Reports**: Comprehensive reports with strengths, weaknesses, and recommendations
- **Email Notifications**: Automated email reports sent to HR

## Tech Stack

### Backend
- **FastAPI**: Modern Python web framework
- **SQLAlchemy**: Database ORM
- **OpenRouter**: LLM API for question generation and evaluation
- **Whisper**: OpenAI's speech recognition model
- **InsightFace/ArcFace**: Face recognition for identity verification
- **OpenCV**: Video/image processing

### Frontend
- **React**: UI library
- **TypeScript**: Type safety
- **Tailwind CSS**: Styling
- **Vite**: Build tool
- **React Router**: Navigation
- **React Webcam**: Video capture
- **RecordRTC**: Audio recording

## Setup Instructions

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file from `.env.example`:
```bash
cp .env.example .env
```

5. Update `.env` with your configuration:
```env
DATABASE_URL=sqlite:///./interview.db
SECRET_KEY=your-secret-key-here-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
OPENROUTER_API_KEY=your-openrouter-api-key
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
HR_EMAIL=hr@company.com
UPLOAD_DIR=./uploads
```

6. Run the backend server:
```bash
uvicorn main:app --reload --port 8000
```

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Create a `.env` file (optional, defaults to localhost:8000):
```env
VITE_API_URL=http://localhost:8000
```

4. Run the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## Usage Flow

1. **Registration/Login**: User creates an account or logs in
2. **CV Upload**: User uploads their CV (PDF format)
3. **Profile Setup**: User uploads photo and optionally ID document, and provides job description
4. **Interview**: 
   - Questions are generated based on CV and job description
   - User answers questions via text or voice
   - Live video monitoring verifies identity
   - Each answer is evaluated in real-time
5. **Completion**: Interview report is generated and sent to HR via email

## API Endpoints

### Authentication
- `POST /register` - Register new user
- `POST /token` - Login and get access token
- `GET /me` - Get current user info

### Interview Flow
- `POST /upload-cv` - Upload CV file
- `POST /update-profile` - Update profile with photo and ID
- `POST /create-interview` - Create new interview session
- `GET /interview/{id}/questions` - Get interview questions
- `POST /interview/{id}/answer` - Submit answer to question
- `POST /interview/{id}/complete` - Complete interview and generate report
- `GET /interview/{id}/report` - Get interview report

## Configuration

### OpenRouter API
Get your API key from [OpenRouter](https://openrouter.ai/) and add it to `.env`

### Email Configuration
For Gmail, you'll need to:
1. Enable 2-factor authentication
2. Generate an app-specific password
3. Use that password in `SMTP_PASSWORD`

### Face Recognition
The platform uses InsightFace (ArcFace) for face verification. The model will be downloaded automatically on first use.

### Whisper Model
Whisper base model will be downloaded automatically on first use (~150MB).

## Production Deployment

### Backend
- Use a production ASGI server like Gunicorn with Uvicorn workers
- Set up proper database (PostgreSQL recommended)
- Configure environment variables securely
- Set up SSL/TLS certificates

### Frontend
- Build for production: `npm run build`
- Serve static files using Nginx or similar
- Configure CORS properly for production domain

## Notes

- Face verification requires InsightFace models (downloaded automatically)
- Whisper model download happens on first use
- For production, consider using GPU for faster inference
- Video monitoring captures frames every 5 seconds for verification
- All uploaded files are stored in the `uploads` directory

## License

MIT License

