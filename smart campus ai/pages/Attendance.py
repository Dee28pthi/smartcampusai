import streamlit as st
import os
import pandas as pd
import plotly.express as px
from utils.helper import init_page_config, display_header, check_login_status, get_base64_image
from utils.database import load_json
from config.config import ATTENDANCE_DB, ASSETS_DIR

# Verify login credentials
check_login_status()

# Configure page layout and style
init_page_config("Attendance - Smart Campus AI", "📅")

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

# Renders page header
display_header("Attendance Analytics", "Monitor your course lecture attendance record, review monthly trends, and trace requirements.")

# Fetch data from DB
attendance_data = load_json(ATTENDANCE_DB).get("attendance", [])
student_record = None

for record in attendance_data:
    if record.get("student_id") == student_id:
        student_record = record
        break

if not student_record:
    st.info("ℹ️ No attendance record could be loaded for this Student ID.")
    st.stop()

# Parse subjects and monthly details
subjects = student_record.get("subjects", {})
monthly_history = student_record.get("monthly_history", {})

# Calculate overall attendance average
avg_attendance = sum(subjects.values()) / len(subjects) if subjects else 0

# Row 1: Metrics
st.markdown("### 📊 Status Overview")
m1, m2, m3 = st.columns(3)
with m1:
    color = "#FF7675" if avg_attendance < 75 else "#00CEC9"
    st.markdown(
        f"""
        <div class="glass-card" style="text-align: center;">
            <div style="font-size: 1.1rem; color: #A0AEC0;">Average Attendance</div>
            <div style="font-size: 2.8rem; font-weight: 700; color: {color}; margin: 10px 0;">{avg_attendance:.1f}%</div>
            <div style="font-size: 0.85rem; color: #A0AEC0;">Required: <b>75.0%</b></div>
        </div>
        """,
        unsafe_allow_html=True
    )
with m2:
    shortage_subjects = sum(1 for v in subjects.values() if v < 75)
    color_shortage = "#00CEC9" if shortage_subjects == 0 else "#FF7675"
    st.markdown(
        f"""
        <div class="glass-card" style="text-align: center;">
            <div style="font-size: 1.1rem; color: #A0AEC0;">Shortage Subjects</div>
            <div style="font-size: 2.8rem; font-weight: 700; color: {color_shortage}; margin: 10px 0;">{shortage_subjects}</div>
            <div style="font-size: 0.85rem; color: #A0AEC0;">Subjects under 75% limit</div>
        </div>
        """,
        unsafe_allow_html=True
    )
with m3:
    status_label = "Debarred" if avg_attendance < 75 else ("Warning" if shortage_subjects > 0 else "Good Standing")
    status_color = "#FF7675" if avg_attendance < 75 else ("#fed330" if shortage_subjects > 0 else "#00CEC9")
    st.markdown(
        f"""
        <div class="glass-card" style="text-align: center;">
            <div style="font-size: 1.1rem; color: #A0AEC0;">Exam Eligibility</div>
            <div style="font-size: 2.2rem; font-weight: 700; color: {status_color}; margin: 15px 0;">{status_label}</div>
            <div style="font-size: 0.85rem; color: #A0AEC0;">Grounded on attendance policy</div>
        </div>
        """,
        unsafe_allow_html=True
    )

# Warning notifications
if avg_attendance < 75:
    st.markdown(
        f"""
        <div class="attendance-warning">
            🚨 <b>Critical Warning:</b> Your average attendance ({avg_attendance:.1f}%) is below the minimum required 75%. You will be blocked from appearing in the upcoming End Semester Examinations unless condoned.
        </div>
        """,
        unsafe_allow_html=True
    )
elif shortage_subjects > 0:
    st.markdown(
        f"""
        <div class="attendance-warning" style="background: rgba(254,211,48,0.06); border-left-color: #fed330; color: #fed330;">
            ⚠️ <b>Warning:</b> You are falling behind in {shortage_subjects} specific course modules. Please ensure you attend the next few sessions to restore standard eligibility.
        </div>
        """,
        unsafe_allow_html=True
    )

st.markdown("---")

# Row 2: Subject breakdown with inline progress bars
col_left, col_right = st.columns([3, 2])

with col_left:
    st.markdown("### 📚 Subject-wise Breakdown")
    for subject_name, percentage in subjects.items():
        sub_color = "red" if percentage < 75 else "blue"
        # Display subject row
        col_name, col_perc = st.columns([3, 1])
        with col_name:
            st.markdown(f"**{subject_name}**")
        with col_perc:
            # Color code in markdown text
            txt_color = "#FF7675" if percentage < 75 else "#00CEC9"
            st.markdown(f"<span style='color: {txt_color}; font-weight: 600;'>{percentage}%</span>", unsafe_allow_html=True)
            
        # Draw progress bar
        st.progress(percentage / 100)
        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

with col_right:
    st.markdown("### 📈 Monthly Trends")
    if monthly_history:
        df_month = pd.DataFrame(list(monthly_history.items()), columns=["Month", "Avg Attendance"])
        fig = px.line(
            df_month, 
            x="Month", 
            y="Avg Attendance", 
            markers=True,
            line_shape="spline",
            color_discrete_sequence=["#6C5CE7"]
        )
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#A0AEC0',
            yaxis_range=[50, 100],
            xaxis_title="",
            yaxis_title="Monthly Average (%)",
            margin=dict(l=20, r=20, t=10, b=20),
            height=280
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No monthly trend data available.")
