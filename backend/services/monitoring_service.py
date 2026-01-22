import cv2
import numpy as np
from PIL import Image
import io
import whisper
import os
from typing import Tuple
import tempfile

# Initialize face recognition model (ArcFace via insightface)
face_model = None
whisper_model = None

def get_face_model():
    """Initialize ArcFace model"""
    global face_model
    if face_model is None:
        try:
            # Using insightface for face recognition
            from insightface import app as face_app
            face_model = face_app.FaceAnalysis(providers=['CPUExecutionProvider'])
            face_model.prepare(ctx_id=0, det_size=(640, 640))
        except Exception as e:
            print(f"Error loading face model: {e}")
            print("Face verification will be skipped. Install insightface for full functionality.")
            face_model = None
    return face_model

def get_whisper_model():
    """Initialize Whisper model"""
    global whisper_model
    if whisper_model is None:
        try:
            whisper_model = whisper.load_model("base")
        except Exception as e:
            print(f"Error loading Whisper model: {e}")
            whisper_model = None
    return whisper_model

async def verify_face(video_file, reference_photo_path: str) -> bool:
    """Verify if the face in video matches the reference photo"""
    try:
        face_model = get_face_model()
        if not face_model:
            return True  # Skip verification if model not available
        
        # Load reference photo
        ref_img = cv2.imread(reference_photo_path)
        if ref_img is None:
            return True
        
        ref_faces = face_model.get(ref_img)
        if not ref_faces:
            return False
        
        ref_embedding = ref_faces[0].embedding
        
        # Process video file (could be image blob from frontend)
        video_content = await video_file.read()
        video_file.seek(0)
        
        # Try to decode as image first (frontend sends image blob)
        try:
            nparr = np.frombuffer(video_content, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            if frame is None:
                # If not an image, try as video
                with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp_file:
                    tmp_file.write(video_content)
                    tmp_path = tmp_file.name
                
                try:
                    cap = cv2.VideoCapture(tmp_path)
                    ret, frame = cap.read()
                    cap.release()
                    if not ret:
                        return False
                finally:
                    os.unlink(tmp_path)
        except:
            return False
        
        # Get face from frame
        faces = face_model.get(frame)
        if not faces:
            return False
        
        # Compare embeddings
        current_embedding = faces[0].embedding
        similarity = np.dot(ref_embedding, current_embedding) / (
            np.linalg.norm(ref_embedding) * np.linalg.norm(current_embedding)
        )
        
        # Threshold for face matching (adjust as needed)
        threshold = 0.6
        return similarity > threshold
            
    except Exception as e:
        print(f"Error in face verification: {e}")
        return True  # Allow if verification fails

async def process_audio(audio_file) -> str:
    """Transcribe audio using Whisper"""
    try:
        whisper_model = get_whisper_model()
        if not whisper_model:
            return ""
        
        # Read audio file
        audio_content = await audio_file.read()
        audio_file.seek(0)
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as tmp_file:
            tmp_file.write(audio_content)
            tmp_path = tmp_file.name
        
        try:
            # Transcribe
            result = whisper_model.transcribe(tmp_path)
            return result["text"]
        finally:
            os.unlink(tmp_path)
            
    except Exception as e:
        print(f"Error in audio processing: {e}")
        return ""
