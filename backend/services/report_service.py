import os
from typing import Dict, List
from jinja2 import Template
import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
from services.llm_service import call_llm
import json

load_dotenv()

SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
HR_EMAIL = os.getenv("HR_EMAIL", "hr@company.com")

async def generate_report(user, interview, answers: List[Dict]) -> Dict:
    """Generate comprehensive interview report"""
    total_score = sum(answer["score"] for answer in answers)
    average_score = total_score / len(answers) if answers else 0
    
    # Generate detailed analysis using LLM
    answers_text = "\n\n".join([
        f"Q: {a['question']}\nA: {a['answer']}\nScore: {a['score']}/10\nFeedback: {a['feedback']}"
        for a in answers
    ])
    
    prompt = f"""Analyze this interview performance and provide:
1. Overall assessment
2. Key strengths (3-5 points)
3. Areas for improvement (3-5 points)
4. Recommendation (hire/consider/not suitable)

Interview Answers:
{answers_text}

Average Score: {average_score}/10

Return ONLY a JSON object with "overall_assessment", "strengths" (array), "weaknesses" (array), and "recommendation" fields."""

    messages = [
        {"role": "system", "content": "You are an expert HR analyst. Always respond with valid JSON only."},
        {"role": "user", "content": prompt}
    ]
    
    try:
        response = await call_llm(messages)
        response = response.strip()
        if response.startswith("```"):
            response = response.split("```")[1]
            if response.startswith("json"):
                response = response[4:]
        response = response.strip()
        
        analysis = json.loads(response)
    except Exception as e:
        print(f"Error generating analysis: {e}")
        analysis = {
            "overall_assessment": "Interview completed successfully.",
            "strengths": ["Completed all questions", "Good communication"],
            "weaknesses": ["Could improve technical depth"],
            "recommendation": "Consider"
        }
    
    report = {
        "candidate_name": user.full_name,
        "candidate_email": user.email,
        "job_description": interview.job_description,
        "total_questions": len(answers),
        "average_score": round(average_score, 2),
        "total_score": round(total_score, 2),
        "max_score": len(answers) * 10,
        "answers": answers,
        "analysis": analysis,
        "interview_date": interview.created_at.isoformat()
    }
    
    return report

async def send_email_to_hr(user, interview, report: Dict):
    """Send interview report to HR via email"""
    if not SMTP_USER or not SMTP_PASSWORD:
        print("SMTP credentials not configured. Skipping email.")
        return
    
    # Create email content
    html_content = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 800px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; border-radius: 10px 10px 0 0; }}
            .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; }}
            .score {{ font-size: 48px; font-weight: bold; color: #667eea; }}
            .section {{ margin: 20px 0; padding: 15px; background: white; border-radius: 5px; }}
            .strength {{ color: #28a745; }}
            .weakness {{ color: #dc3545; }}
            ul {{ list-style-type: none; padding: 0; }}
            li {{ padding: 8px; margin: 5px 0; border-left: 3px solid #667eea; padding-left: 15px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>Interview Report</h1>
                <p>Candidate: {report['candidate_name']}</p>
                <p>Email: {report['candidate_email']}</p>
            </div>
            <div class="content">
                <div class="section">
                    <h2>Overall Score</h2>
                    <div class="score">{report['average_score']}/10</div>
                    <p>Total: {report['total_score']}/{report['max_score']}</p>
                </div>
                
                <div class="section">
                    <h2>Overall Assessment</h2>
                    <p>{report['analysis'].get('overall_assessment', 'N/A')}</p>
                </div>
                
                <div class="section">
                    <h2 class="strength">Strengths</h2>
                    <ul>
                        {''.join([f'<li>{s}</li>' for s in report['analysis'].get('strengths', [])])}
                    </ul>
                </div>
                
                <div class="section">
                    <h2 class="weakness">Areas for Improvement</h2>
                    <ul>
                        {''.join([f'<li>{w}</li>' for w in report['analysis'].get('weaknesses', [])])}
                    </ul>
                </div>
                
                <div class="section">
                    <h2>Recommendation</h2>
                    <p><strong>{report['analysis'].get('recommendation', 'N/A')}</strong></p>
                </div>
                
                <div class="section">
                    <h2>Detailed Answers</h2>
                    {''.join([f'''
                    <div style="margin: 15px 0; padding: 15px; background: #f0f0f0; border-radius: 5px;">
                        <h3>Q: {a['question']}</h3>
                        <p><strong>Answer:</strong> {a['answer']}</p>
                        <p><strong>Score:</strong> {a['score']}/10</p>
                        <p><strong>Feedback:</strong> {a['feedback']}</p>
                    </div>
                    ''' for a in report['answers']])}
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    
    # Create message
    message = MIMEMultipart("alternative")
    message["Subject"] = f"Interview Report - {user.full_name}"
    message["From"] = SMTP_USER
    message["To"] = HR_EMAIL
    
    # Add HTML content
    html_part = MIMEText(html_content, "html")
    message.attach(html_part)
    
    # Send email
    try:
        await aiosmtplib.send(
            message,
            hostname=SMTP_HOST,
            port=SMTP_PORT,
            username=SMTP_USER,
            password=SMTP_PASSWORD,
            start_tls=True
        )
        print(f"Email sent successfully to {HR_EMAIL}")
    except Exception as e:
        print(f"Error sending email: {e}")

