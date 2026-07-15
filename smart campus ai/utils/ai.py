import os
import logging
import google.generativeai as genai
from dotenv import load_dotenv
from utils.database import load_json
from config.config import CAMPUS_DATA_DB, EVENTS_DB, NOTICES_DB, TIMETABLE_DB

# Configure logger
logger = logging.getLogger("smart_campus_ai")

# Load environment variables
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
model_ready = False

if api_key and api_key.strip() != "YOUR_GEMINI_API_KEY_HERE":
    try:
        genai.configure(api_key=api_key)
        model_ready = True
        logger.info("Gemini API configured successfully.")
    except Exception as e:
        logger.error(f"Failed to configure Gemini API: {e}")
else:
    logger.warning("Gemini API key not found or is placeholder in environment (.env).")

def build_system_instruction(student_info: dict = None) -> str:
    """
    Load data from the campus databases and build a grounding context 
    system prompt for the Gemini AI.
    """
    # Load raw database data
    campus_data = load_json(CAMPUS_DATA_DB)
    events_data = load_json(EVENTS_DB).get("events", [])
    notices_data = load_json(NOTICES_DB).get("notices", [])
    timetable_data = load_json(TIMETABLE_DB).get("timetable", {})

    student_context = ""
    if student_info:
        student_context = f"""
Student Profile Context:
- Name: {student_info.get('name')}
- Student ID: {student_info.get('student_id')}
- Department: {student_info.get('department')}
- Year: {student_info.get('year')}
- Email: {student_info.get('email')}
"""

    context_prompt = f"""
You are the Smart Campus AI Assistant for {campus_data.get('campus_name', 'our college')}.
You must answer queries using the official campus data and guidelines provided below.
If a query is outside the scope of campus guidelines or cannot be answered with the facts, politely say so.

{student_context}

Campus Profile:
- Established: {campus_data.get('established')}
- Location: {campus_data.get('location')}
- Contact: {campus_data.get('contact', {})}
- Working Hours: {campus_data.get('timings', {}).get('college_hours')}
- Library Hours: Weekdays: {campus_data.get('timings', {}).get('library', {}).get('weekdays')}, Weekends: {campus_data.get('timings', {}).get('library', {}).get('weekends')}
- Canteen Hours: {campus_data.get('timings', {}).get('canteen')}
- Hostel Rules: {", ".join(campus_data.get('hostel', {}).get('rules', []))}
- Hostel Warden: {campus_data.get('hostel', {}).get('warden')}
- Grading System: {campus_data.get('grading_system', {})}
- Attendance Policy: Minimum required is {campus_data.get('attendance_policy', {}).get('minimum_percentage')}%: {campus_data.get('attendance_policy', {}).get('consequence')}

Campus Departments:
{campus_data.get('departments', [])}

Current Notices:
{notices_data}

Upcoming Campus Events:
{events_data}

Weekly Lecture Timetable:
{timetable_data}

Rules:
1. Provide accurate, helpful, and concise answers based ONLY on the campus data provided.
2. If asked about user's specific details (like timetable, departments, classes), refer to the student's context.
3. Be professional, student-friendly, and polite.
"""
    return context_prompt

def get_chat_response(prompt: str, chat_history: list = None, student_info: dict = None) -> str:
    """
    Get response from the Gemini API model grounded in college facts.
    Maintains and builds on conversation history.
    """
    if not model_ready:
        return (
            "⚠️ **Gemini API Key is missing or invalid.**\n\n"
            "Please configure the `GEMINI_API_KEY` in the `.env` file in the root directory to activate the AI Assistant."
        )

    try:
        # Build grounding system instruction
        system_instruction = build_system_instruction(student_info)
        
        # We will use gemini-1.5-flash as the standard, robust, fast model
        model = genai.GenerativeModel(
            model_name="gemini-1.5-flash",
            system_instruction=system_instruction
        )
        
        # Convert chat history format from streamlit to google-genai format if present
        # Format required by Gemini chat: list of {"role": "user"|"model", "parts": [text]}
        contents = []
        if chat_history:
            for message in chat_history:
                role = "user" if message["role"] == "user" else "model"
                contents.append({
                    "role": role,
                    "parts": [message["content"]]
                })
        
        # Add current user prompt
        contents.append({
            "role": "user",
            "parts": [prompt]
        })
        
        # Generate response
        response = model.generate_content(contents)
        return response.text
    except Exception as e:
        logger.error(f"Error calling Gemini API: {e}")
        return f"❌ **An error occurred while generating response:** {str(e)}"
