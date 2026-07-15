import streamlit as st
from dotenv import load_dotenv
import os

# Load env variables
load_dotenv()

# Initialize session states
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user" not in st.session_state:
    st.session_state.user = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Define navigation routing based on login status
if not st.session_state.logged_in:
    login_page = st.Page("pages/Login.py", title="Login", icon="🔒", default=True)
    register_page = st.Page("pages/Register.py", title="Register", icon="📝")
    pg = st.navigation([login_page, register_page], position="hidden") # Hide sidebar navigation entirely when logged out
else:
    dashboard = st.Page("pages/Dashboard.py", title="Dashboard", icon="📊", default=True)
    ai_assistant = st.Page("pages/AI_Assistant.py", title="AI Assistant", icon="🤖")
    attendance = st.Page("pages/Attendance.py", title="Attendance", icon="📅")
    timetable = st.Page("pages/Timetable.py", title="Timetable", icon="🕒")
    notices = st.Page("pages/Notices.py", title="Notices", icon="🔔")
    events = st.Page("pages/Events.py", title="Events", icon="📢")
    feedback = st.Page("pages/Feedback.py", title="Feedback", icon="💬")
    settings = st.Page("pages/Settings.py", title="Settings", icon="⚙️")
    
    pg = st.navigation({
        "Menu": [dashboard, ai_assistant, attendance, timetable, notices, events, feedback, settings]
    })

# Run the navigation controller
pg.run()
