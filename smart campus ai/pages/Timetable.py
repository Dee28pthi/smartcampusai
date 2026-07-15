import streamlit as st
import os
from datetime import datetime
from utils.helper import init_page_config, display_header, check_login_status, get_base64_image
from utils.database import load_json
from config.config import TIMETABLE_DB, ASSETS_DIR

# Verify login credentials
check_login_status()

# Configure page layout and style
init_page_config("Timetable - Smart Campus AI", "🕒")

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
display_header("Weekly Lecture Timetable", "View daily schedules, classroom allocations, faculty details, and monitor live lectures.")

# Load timetable data
timetable_data = load_json(TIMETABLE_DB).get("timetable", {})

def is_time_in_slot(time_slot: str) -> bool:
    """Helper to check if current time falls within a given 'HH:MM AM/PM - HH:MM AM/PM' slot."""
    try:
        start_str, end_str = time_slot.split(" - ")
        fmt = "%I:%M %p"
        start_time = datetime.strptime(start_str.strip(), fmt).time()
        end_time = datetime.strptime(end_str.strip(), fmt).time()
        current_time = datetime.now().time()
        return start_time <= current_time <= end_time
    except Exception:
        return False

# Display current day details
current_day = datetime.now().strftime("%A")
current_time_str = datetime.now().strftime("%I:%M %p")

st.markdown(f"### 📅 Today is **{current_day}** | Time: **{current_time_str}**")

# Section 1: Today's Classes List
st.markdown("#### ⚡ Today's Lectures")
today_lectures = timetable_data.get(current_day, [])

if not today_lectures:
    st.info("🎉 No lectures scheduled for today! Enjoy your day.")
else:
    # Render lectures
    cols_lectures = st.columns(len(today_lectures))
    for idx, lecture in enumerate(today_lectures):
        with cols_lectures[idx]:
            is_active = is_time_in_slot(lecture.get("time"))
            border_style = "border: 2px solid #00CEC9; box-shadow: 0 0 15px rgba(0, 206, 201, 0.4);" if is_active else ""
            status_badge = '<div style="background-color: #00CEC9; color: black; font-size: 0.75rem; font-weight: 700; padding: 2px 8px; border-radius: 20px; display: inline-block; margin-bottom: 5px;">⚡ LIVE NOW</div>' if is_active else ""
            
            st.markdown(
                f"""
                <div class="glass-card" style="{border_style} padding: 18px; min-height: 180px;">
                    {status_badge}
                    <div style="font-size: 0.85rem; color: #A0AEC0;">{lecture.get("time")}</div>
                    <h4 style="margin: 8px 0; color: white;">{lecture.get("subject")}</h4>
                    <div style="font-size: 0.85rem; color: #E2E8F0; margin-top: 5px;">📍 Room: <b>{lecture.get("classroom")}</b></div>
                    <div style="font-size: 0.8rem; color: #A0AEC0; margin-top: 3px;">👨‍🏫 {lecture.get("faculty")}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

st.markdown("---")

# Section 2: Full Weekly Timetable
st.markdown("### 🗓️ Weekly Schedule")

days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
tabs = st.tabs(days)

for index, day in enumerate(days):
    with tabs[index]:
        lectures = timetable_data.get(day, [])
        if not lectures:
            st.info(f"No lectures scheduled for {day}.")
        else:
            # Build weekly timetable grid or tables
            timetable_list = []
            for lec in lectures:
                timetable_list.append({
                    "Time Slot": lec.get("time"),
                    "Subject": lec.get("subject"),
                    "Classroom": lec.get("classroom"),
                    "Faculty": lec.get("faculty")
                })
            df_day = pd.DataFrame(timetable_list)
            st.dataframe(
                df_day,
                column_config={
                    "Time Slot": st.column_config.TextColumn("Time Slot", width="medium"),
                    "Subject": st.column_config.TextColumn("Subject", width="large"),
                    "Classroom": st.column_config.TextColumn("Classroom", width="small"),
                    "Faculty": st.column_config.TextColumn("Faculty", width="medium")
                },
                hide_index=True,
                use_container_width=True
            )
