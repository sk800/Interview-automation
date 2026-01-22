import httpx
import os
from typing import List, Dict
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1/chat/completions"

async def call_llm(messages: List[Dict], model: str = "openai/gpt-4") -> str:
    """Call OpenRouter API"""
    if not OPENROUTER_API_KEY:
        raise ValueError("OPENROUTER_API_KEY not set")
    
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": model,
        "messages": messages
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.post(OPENROUTER_BASE_URL, json=data, headers=headers, timeout=30.0)
        response.raise_for_status()
        result = response.json()
        return result["choices"][0]["message"]["content"]

async def generate_questions(cv_data: Dict, job_description: str) -> List[Dict]:
    """Generate interview questions based on CV and job description"""
    cv_text = cv_data.get("text", "")
    skills = ", ".join(cv_data.get("skills", []))
    
    prompt = f"""You are an expert interviewer. Based on the candidate's CV and job description, generate 5-7 relevant interview questions.

Candidate CV:
{cv_text[:2000]}

Key Skills: {skills}

Job Description:
{job_description[:1000]}

Generate questions that:
1. Assess technical skills relevant to the job
2. Evaluate experience and problem-solving abilities
3. Test communication and soft skills
4. Are appropriate for the role

Return ONLY a JSON array of objects, each with "question" and "type" fields. Type can be "text", "technical", or "behavioral".
Example format:
[
  {{"question": "Tell me about your experience with React", "type": "technical"}},
  {{"question": "How do you handle tight deadlines?", "type": "behavioral"}}
]"""

    messages = [
        {"role": "system", "content": "You are a helpful assistant that generates interview questions. Always respond with valid JSON only."},
        {"role": "user", "content": prompt}
    ]
    
    try:
        response = await call_llm(messages)
        # Parse JSON response
        import json
        # Remove markdown code blocks if present
        response = response.strip()
        if response.startswith("```"):
            response = response.split("```")[1]
            if response.startswith("json"):
                response = response[4:]
        response = response.strip()
        
        questions = json.loads(response)
        return questions if isinstance(questions, list) else []
    except Exception as e:
        print(f"Error generating questions: {e}")
        # Fallback questions
        return [
            {"question": "Tell me about yourself and your background.", "type": "behavioral"},
            {"question": "What interests you about this position?", "type": "behavioral"},
            {"question": "Describe a challenging project you worked on.", "type": "technical"},
            {"question": "How do you stay updated with industry trends?", "type": "behavioral"},
            {"question": "What are your strengths and weaknesses?", "type": "behavioral"}
        ]

async def evaluate_answer(question: str, answer: str) -> Dict:
    """Evaluate an answer and provide score (0-10) and feedback"""
    prompt = f"""You are an expert interviewer evaluating a candidate's answer. Provide a score from 0-10 and detailed feedback.

Question: {question}

Answer: {answer}

Evaluate based on:
1. Relevance to the question
2. Depth and clarity of response
3. Technical accuracy (if applicable)
4. Communication skills
5. Examples and evidence provided

Return ONLY a JSON object with "score" (float 0-10) and "feedback" (string) fields.
Example:
{{"score": 8.5, "feedback": "The candidate provided a clear and relevant answer with good examples..."}}"""

    messages = [
        {"role": "system", "content": "You are a helpful assistant that evaluates interview answers. Always respond with valid JSON only."},
        {"role": "user", "content": prompt}
    ]
    
    try:
        response = await call_llm(messages)
        # Parse JSON response
        import json
        response = response.strip()
        if response.startswith("```"):
            response = response.split("```")[1]
            if response.startswith("json"):
                response = response[4:]
        response = response.strip()
        
        evaluation = json.loads(response)
        return {
            "score": float(evaluation.get("score", 5.0)),
            "feedback": evaluation.get("feedback", "No feedback provided.")
        }
    except Exception as e:
        print(f"Error evaluating answer: {e}")
        # Fallback evaluation
        return {
            "score": 5.0,
            "feedback": "Answer received. Evaluation pending."
        }

