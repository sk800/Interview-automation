# Backend Startup Guide

## Quick Start

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Create .env file:**
```bash
# Copy env_template.txt to .env and fill in your values
cp env_template.txt .env
```

3. **Run the backend:**
```bash
python run.py
```

The backend will start on **port 8002** at `http://localhost:8002`

## Important Notes

- **Port**: Backend runs on port 8002 (changed from 8000)
- **Email Validation**: `pydantic[email]` is included in requirements, which installs `email-validator`
- **CORS**: Frontend origins are configured for localhost:3000, localhost:5173, and localhost:8002

## Common Issues Fixed

1. ✅ Fixed typo: `np.frombuffer` → `np.frombuffer` in monitoring_service.py
2. ✅ Port changed to 8002
3. ✅ Frontend API URL updated to use port 8002
4. ✅ Requirements.txt fixed (pydantic[email] properly configured)

## API Documentation

Once running, visit: `http://localhost:8002/docs` for interactive API documentation

