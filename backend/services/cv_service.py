import PyPDF2
import pdfplumber
from typing import Dict
import os

async def process_cv(cv_path: str) -> Dict:
    """Extract text from CV and return structured data"""
    text = ""
    
    # Try pdfplumber first (better for complex PDFs)
    try:
        with pdfplumber.open(cv_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
    except:
        # Fallback to PyPDF2
        try:
            with open(cv_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text()
        except Exception as e:
            print(f"Error reading PDF: {e}")
            return {"text": "", "error": str(e)}
    
    # Basic extraction (can be enhanced with NLP)
    cv_data = {
        "text": text,
        "skills": extract_skills(text),
        "experience": extract_experience(text),
        "education": extract_education(text)
    }
    
    return cv_data

def extract_skills(text: str) -> list:
    """Extract skills from CV text"""
    # Common skills keywords
    skills_keywords = [
        "python", "javascript", "react", "node", "java", "c++", "sql",
        "machine learning", "ai", "deep learning", "tensorflow", "pytorch",
        "aws", "docker", "kubernetes", "git", "agile", "scrum"
    ]
    
    found_skills = []
    text_lower = text.lower()
    for skill in skills_keywords:
        if skill in text_lower:
            found_skills.append(skill.title())
    
    return found_skills

def extract_experience(text: str) -> str:
    """Extract experience section"""
    # Simple extraction - can be enhanced
    lines = text.split('\n')
    experience_lines = []
    in_experience = False
    
    for line in lines:
        if any(keyword in line.lower() for keyword in ["experience", "work", "employment"]):
            in_experience = True
        if in_experience and line.strip():
            experience_lines.append(line.strip())
            if len(experience_lines) > 10:  # Limit to first 10 lines
                break
    
    return "\n".join(experience_lines[:10])

def extract_education(text: str) -> str:
    """Extract education section"""
    lines = text.split('\n')
    education_lines = []
    in_education = False
    
    for line in lines:
        if any(keyword in line.lower() for keyword in ["education", "degree", "university", "college"]):
            in_education = True
        if in_education and line.strip():
            education_lines.append(line.strip())
            if len(education_lines) > 5:
                break
    
    return "\n".join(education_lines[:5])

