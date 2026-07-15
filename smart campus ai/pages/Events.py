import streamlit as st
import os
from utils.helper import init_page_config, display_header, check_login_status, get_base64_image
from utils.database import load_json, save_json
from config.config import EVENTS_DB, ASSETS_DIR

# Verify login credentials
check_login_status()

# Configure page layout and style
init_page_config("Events - Smart Campus AI", "📢")

user = st.session_state.user
student_id = user.get("student_id")
student_email = user.get("email")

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
display_header("Campus Events Portal", "Browse upcoming campus events, contests, seminars, and manage your registrations.")

# Load events data
events_db = load_json(EVENTS_DB)
events_list = events_db.get("events", [])

# Handle event registrations
def handle_registration(event_id: str, action: str):
    """Adds or removes the logged-in student email from the event's registration database."""
    for ev in events_list:
        if ev.get("id") == event_id:
            regs = ev.get("registrations", [])
            if action == "register":
                if student_email not in regs:
                    regs.append(student_email)
            elif action == "cancel":
                if student_email in regs:
                    regs.remove(student_email)
            ev["registrations"] = regs
            break
            
    events_db["events"] = events_list
    if save_json(EVENTS_DB, events_db):
        st.toast(
            "🎉 Registration status updated!" if action == "register" else "ℹ️ Registration cancelled.",
            icon="✅" if action == "register" else "🔔"
        )
        # Briefly rerun to reload UI state
        st.rerun()
    else:
        st.error("Failed to update registration database.")

# Display Events Grid
if not events_list:
    st.info("No upcoming events scheduled at this moment. Check back soon!")
else:
    # Build columns for grid (2 cards per row)
    cols = st.columns(2)
    for idx, event in enumerate(events_list):
        col_idx = idx % 2
        with cols[col_idx]:
            event_id = event.get("id")
            title = event.get("title")
            date = event.get("date")
            time = event.get("time", "TBD")
            venue = event.get("venue")
            description = event.get("description", "")
            registrations = event.get("registrations", [])
            
            is_registered = student_email in registrations
            reg_count = len(registrations)
            
            # Card UI
            st.markdown(
                f"""
                <div class="glass-card" style="min-height: 230px; margin-bottom: 20px;">
                    <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap;">
                        <span style="font-size: 0.85rem; color: #00CEC9; font-weight: 500;">📅 {date} | 🕒 {time}</span>
                        <span style="background-color: rgba(255,255,255,0.06); color: #E2E8F0; font-size: 0.8rem; padding: 2px 8px; border-radius: 12px; font-weight: 500;">👥 {reg_count} registered</span>
                    </div>
                    <h3 style="color: white; margin: 10px 0 5px 0;">{title}</h3>
                    <p style="font-size: 0.85rem; color: #A0AEC0; margin: 3px 0 8px 0;">📍 <b>Venue:</b> {venue}</p>
                    <p style="color: #E2E8F0; font-size: 0.9rem; line-height: 1.4; min-height: 50px;">{description}</p>
                </div>
                """,
                unsafe_allow_html=True
            )
            
            # Action Buttons under card
            if is_registered:
                st.success("✅ You are registered for this event")
                if st.button("Cancel Registration", key=f"cancel_{event_id}", type="secondary", use_container_width=True):
                    handle_registration(event_id, "cancel")
            else:
                if st.button("Register Now", key=f"reg_{event_id}", type="primary", use_container_width=True):
                    handle_registration(event_id, "register")
                    
            st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)
