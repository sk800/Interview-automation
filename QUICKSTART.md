# Quick Start Guide

## Prerequisites

- Python 3.8+
- Node.js 16+
- npm or yarn

## Backend Setup (5 minutes)

1. **Navigate to backend directory:**
```bash
cd backend
```

2. **Create virtual environment:**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Configure environment:**
```bash
# Copy example file
cp .env.example .env

# Edit .env and add your OpenRouter API key
# Get one from: https://openrouter.ai/
```

5. **Start backend:**
```bash
python run.py
# Or: uvicorn main:app --reload --port 8000
```

Backend will run on `http://localhost:8000`

## Frontend Setup (3 minutes)

1. **Navigate to frontend directory:**
```bash
cd frontend
```

2. **Install dependencies:**
```bash
npm install
```

3. **Start frontend:**
```bash
npm run dev
```

Frontend will run on `http://localhost:3000`

## First Run

1. Open `http://localhost:3000` in your browser
2. Register a new account
3. Upload your CV (PDF format)
4. Complete your profile (upload photo, add job description)
5. Start the interview!

## Important Notes

- **OpenRouter API Key**: Required for question generation and evaluation
  - Sign up at https://openrouter.ai/
  - Add your API key to `backend/.env`

- **Email Configuration** (Optional):
  - For Gmail: Enable 2FA and create app password
  - Add SMTP credentials to `backend/.env`
  - If not configured, reports won't be emailed but will still be generated

- **Model Downloads**:
  - Whisper model (~150MB) downloads automatically on first use
  - InsightFace models download automatically on first use
  - First run may take longer due to model downloads

## Troubleshooting

### Backend won't start
- Check Python version: `python --version` (need 3.8+)
- Ensure virtual environment is activated
- Check if port 8000 is available

### Frontend won't start
- Check Node.js version: `node --version` (need 16+)
- Delete `node_modules` and run `npm install` again
- Check if port 3000 is available

### Face verification not working
- InsightFace models download automatically
- Check internet connection for first-time download
- If issues persist, verification will be skipped (interview still works)

### Audio transcription not working
- Whisper model downloads automatically (~150MB)
- Ensure stable internet for first download
- Check browser microphone permissions

## Production Deployment

For production:
1. Use PostgreSQL instead of SQLite
2. Set up proper environment variables
3. Use production ASGI server (Gunicorn + Uvicorn)
4. Build frontend: `npm run build`
5. Serve static files with Nginx
6. Set up SSL/TLS certificates

