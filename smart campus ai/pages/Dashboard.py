import streamlit as st
import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from utils.helper import init_page_config, display_header, check_login_status, get_base64_image
from utils.database import load_json
from utils.ai import model_ready
from config.config import USERS_DB, ATTENDANCE_DB, EVENTS_DB, NOTICES_DB, TIMETABLE_DB, ASSETS_DIR

# Check login credentials
check_login_status()

# Configure page layout and style
init_page_config("Dashboard - Smart Campus AI", "📊")

user = st.session_state.user
student_id = user.get("student_id")

# Sidebar profile and logout
logo_path = os.path.join(ASSETS_DIR, "logo.png")
logo_base64 = get_base64_image(logo_path)
if logo_base64:
    st.sidebar.markdown(
        f'<div style="text-align: center; margin-bottom: 15px;"><img src="data:image/png;base64,{logo_base64}" style="width: 80px; height: 80px; object-fit: contain;"></div>',
        unsafe_allow_html=True
    )
st.sidebar.markdown(f"<h3 style='text-align: center; color: white;'>Smart Campus AI</h3>", unsafe_allow_html=True)
st.sidebar.markdown(f"<p style='text-align: center; color: #A0AEC0; font-size: 0.9rem;'>Logged in as <b>{user.get('name')}</b><br>ID: {student_id}</p>", unsafe_allow_html=True)

st.sidebar.divider()

if st.sidebar.button("🚪 Log Out", use_container_width=True, type="primary"):
    st.session_state.logged_in = False
    st.session_state.user = None
    st.session_state.chat_history = []
    st.rerun()

# Renders main dashboard headers
display_header("Smart Campus Dashboard", f"Welcome back, {user.get('name')} | Academic Year: Year {user.get('year')} ({user.get('department')})")

# Load data for widgets
attendance_data = load_json(ATTENDANCE_DB).get("attendance", [])
events_data = load_json(EVENTS_DB).get("events", [])
notices_data = load_json(NOTICES_DB).get("notices", [])
timetable_data = load_json(TIMETABLE_DB).get("timetable", {})
users_data = load_json(USERS_DB).get("users", [])

# Find student's attendance record
student_attendance = None
for att in attendance_data:
    if att.get("student_id") == student_id:
        student_attendance = att
        break

# Compute overall attendance
avg_attendance = 0
subject_details = {}
monthly_history = {}
if student_attendance:
    subject_details = student_attendance.get("subjects", {})
    monthly_history = student_attendance.get("monthly_history", {})
    if subject_details:
        avg_attendance = sum(subject_details.values()) / len(subject_details)

# Today's class count
today_name = datetime.now().strftime("%A")
classes_today = timetable_data.get(today_name, [])
class_count = len(classes_today)

# Upcoming events count
upcoming_events_count = len(events_data)

# Latest notice
latest_notice = "No notices available"
if notices_data:
    # Sort by ID descending
    sorted_notices = sorted(notices_data, key=lambda x: x.get("id", 0), reverse=True)
    latest_notice = sorted_notices[0].get("title")

# AI assistant status
ai_status = "🟢 Connected (Gemini 1.5 Flash)" if model_ready else "🔴 Offline (Set API Key)"

# Display Row 1: Metrics (using columns with html cards)
st.markdown("### 📈 Quick Metrics")
col1, col2, col3, col4, col5 = st.columns(5)

# 1. Attendance Card
with col1:
    attendance_color = "#fed330" if avg_attendance < 75 else "#00CEC9"
    st.markdown(
        f"""
        <div class="glass-card" style="text-align: center;">
            <div style="font-size: 2.2rem;">📅</div>
            <div style="font-size: 0.9rem; color: #A0AEC0; margin-top: 5px;">Attendance</div>
            <div style="font-size: 1.8rem; font-weight: 700; color: {attendance_color}; margin-top: 5px;">{avg_attendance:.1f}%</div>
            <div style="font-size: 0.75rem; color: #A0AEC0; margin-top: 5px;">{"⚠️ Below 75%!" if avg_attendance < 75 else "Excellent"}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

# 2. Today's Classes Card
with col2:
    st.markdown(
        f"""
        <div class="glass-card" style="text-align: center;">
            <div style="font-size: 2.2rem;">🕒</div>
            <div style="font-size: 0.9rem; color: #A0AEC0; margin-top: 5px;">Today's Classes</div>
            <div style="font-size: 1.8rem; font-weight: 700; color: #6C5CE7; margin-top: 5px;">{class_count} Lectures</div>
            <div style="font-size: 0.75rem; color: #A0AEC0; margin-top: 5px;">For {today_name}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

# 3. Upcoming Events
with col3:
    st.markdown(
        f"""
        <div class="glass-card" style="text-align: center;">
            <div style="font-size: 2.2rem;">📢</div>
            <div style="font-size: 0.9rem; color: #A0AEC0; margin-top: 5px;">Upcoming Events</div>
            <div style="font-size: 1.8rem; font-weight: 700; color: #FF7675; margin-top: 5px;">{upcoming_events_count} Active</div>
            <div style="font-size: 0.75rem; color: #A0AEC0; margin-top: 5px;">Check events calendar</div>
        </div>
        """,
        unsafe_allow_html=True
    )

# 4. Latest Notice
with col4:
    st.markdown(
        f"""
        <div class="glass-card" style="text-align: center; height: 160px; overflow: hidden;">
            <div style="font-size: 2.2rem;">🔔</div>
            <div style="font-size: 0.9rem; color: #A0AEC0; margin-top: 5px;">Latest Notice</div>
            <div style="font-size: 0.95rem; font-weight: 600; color: #FFFFFF; margin-top: 5px; text-overflow: ellipsis; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;">{latest_notice}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

# 5. AI Assistant status
with col5:
    st.markdown(
        f"""
        <div class="glass-card" style="text-align: center;">
            <div style="font-size: 2.2rem;">🤖</div>
            <div style="font-size: 0.9rem; color: #A0AEC0; margin-top: 5px;">AI Assistant Status</div>
            <div style="font-size: 1.05rem; font-weight: 700; color: {"#00CEC9" if model_ready else "#FF7675"}; margin-top: 15px;">{ai_status}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

# Show attendance warning if below 75%
if avg_attendance > 0 and avg_attendance < 75:
    st.markdown(
        f"""
        <div class="attendance-warning">
            ⚠️ <b>Attendance Alert:</b> Your current average attendance is <b>{avg_attendance:.1f}%</b>, which is below the university requirement of <b>75%</b>. Please attend upcoming lectures to avoid exam debarment.
        </div>
        """,
        unsafe_allow_html=True
    )

# Quick Actions
st.markdown("### ⚡ Quick Actions")
col_qa1, col_qa2, col_qa3, col_qa4 = st.columns(4)
with col_qa1:
    if st.button("💬 Ask AI Assistant", use_container_width=True):
        st.switch_page("pages/AI_Assistant.py")
with col_qa2:
    if st.button("📅 Check Weekly Timetable", use_container_width=True):
        st.switch_page("pages/Timetable.py")
with col_qa3:
    if st.button("🔔 Notice Board", use_container_width=True):
        st.switch_page("pages/Notices.py")
with col_qa4:
    if st.button("📝 Edit Profile & Settings", use_container_width=True):
        st.switch_page("pages/Settings.py")

st.markdown("---")

# Row 2: Charts
st.markdown("### 📊 Campus Analytics")
col_chart1, col_chart2 = st.columns(2)

with col_chart1:
    st.markdown("<h4 style='color: white;'>Subject-wise Attendance (%)</h4>", unsafe_allow_html=True)
    if subject_details:
        df_att = pd.DataFrame(list(subject_details.items()), columns=["Subject", "Attendance"])
        # Highlight subjects under 75% in red
        df_att["Color"] = df_att["Attendance"].apply(lambda x: "#FF7675" if x < 75 else "#6C5CE7")
        
        fig = px.bar(
            df_att, 
            x="Subject", 
            y="Attendance", 
            text="Attendance",
            color="Color",
            color_discrete_map="identity"
        )
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#A0AEC0',
            xaxis_title="",
            yaxis_title="Percentage (%)",
            yaxis_range=[0, 100],
            margin=dict(l=20, r=20, t=10, b=20),
            height=300
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No attendance data found.")

with col_chart2:
    st.markdown("<h4 style='color: white;'>Monthly Attendance Performance Trend</h4>", unsafe_allow_html=True)
    if monthly_history:
        df_trend = pd.DataFrame(list(monthly_history.items()), columns=["Month", "Attendance"])
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df_trend["Month"], 
            y=df_trend["Attendance"], 
            mode='lines+markers',
            line=dict(color='#00CEC9', width=3),
            marker=dict(color='#6C5CE7', size=8),
            name="Monthly Avg"
        ))
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#A0AEC0',
            yaxis_title="Attendance %",
            yaxis_range=[50, 100],
            margin=dict(l=20, r=20, t=10, b=20),
            height=300
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No performance trend data found.")

col_chart3, col_chart4 = st.columns(2)

with col_chart3:
    st.markdown("<h4 style='color: white;'>Student Distribution by Department</h4>", unsafe_allow_html=True)
    if users_data:
        # Build department distribution
        dept_counts = {}
        for u in users_data:
            d = u.get("department", "Unknown")
            dept_counts[d] = dept_counts.get(d, 0) + 1
            
        df_dept = pd.DataFrame(list(dept_counts.items()), columns=["Department", "Students"])
        fig = px.pie(
            df_dept, 
            values="Students", 
            names="Department", 
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#A0AEC0',
            margin=dict(l=20, r=20, t=20, b=20),
            height=300
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No department stats available.")

with col_chart4:
    st.markdown("<h4 style='color: white;'>Event Registrations Summary</h4>", unsafe_allow_html=True)
    if events_data:
        df_events = pd.DataFrame([
            {"Event": ev.get("title"), "Registrations": len(ev.get("registrations", []))}
            for ev in events_data
        ])
        fig = px.bar(
            df_events, 
            x="Event", 
            y="Registrations",
            color_discrete_sequence=["#FF7675"]
        )
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#A0AEC0',
            xaxis_title="",
            yaxis_title="Count",
            margin=dict(l=20, r=20, t=10, b=20),
            height=300
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No event stats available.")

st.markdown("---")

# Recent activity table
st.markdown("### 📋 Recent Campus Activities")

activity_data = [
    {"Date": "2026-07-14", "Activity": "Independence Day Notice Published", "Category": "Notice Board", "Status": "Completed"},
    {"Date": "2026-07-12", "Activity": "Registered for Smart Campus Hackathon", "Category": "Event Registration", "Status": "Active"},
    {"Date": "2026-07-10", "Activity": "Mid-semester Grades Published", "Category": "Academics", "Status": "Released"},
    {"Date": "2026-07-08", "Activity": "Feedback Submitted for Hostel Facilities", "Category": "Feedback", "Status": "Submitted"},
]
df_activity = pd.DataFrame(activity_data)

st.dataframe(
    df_activity,
    column_config={
        "Date": st.column_config.DateColumn("Date", format="YYYY-MM-DD"),
        "Activity": st.column_config.TextColumn("Activity Description"),
        "Category": st.column_config.TextColumn("Category"),
        "Status": st.column_config.TextColumn("Status")
    },
    hide_index=True,
    use_container_width=True
)
