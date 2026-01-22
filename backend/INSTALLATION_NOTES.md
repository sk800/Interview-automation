# Installation Notes for Python 3.14

## Issues Fixed

1. **FastAPI Version**: Upgraded from 0.104.1 to 0.128.0 for compatibility with Pydantic 2.12+
2. **onnxruntime**: Commented out - not available for Python 3.14 yet
3. **insightface**: Commented out - requires onnxruntime
4. **numpy**: Changed to flexible version (>=1.24.0) for Python 3.14 compatibility

## Current Status

✅ All core dependencies installed successfully
✅ FastAPI server can start without errors
✅ Face verification will be skipped (insightface not available)
✅ All other features work normally

## Optional Features (Currently Disabled)

- **Face Verification**: Requires `insightface` and `onnxruntime` which aren't available for Python 3.14 yet
  - The code will gracefully skip face verification if models aren't available
  - Interview will still work, just without face matching

## To Enable Face Verification Later

When onnxruntime becomes available for Python 3.14:
1. Uncomment lines 14-15 in requirements.txt
2. Run: `pip install -r requirements.txt`
3. Face verification will work automatically

## Running the Server

```bash
cd backend
python run.py
```

Server will start on **port 8002** at `http://localhost:8002`

