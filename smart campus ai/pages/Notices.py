import streamlit as st
import os
from utils.helper import init_page_config, display_header, check_login_status, get_base64_image
from utils.database import load_json
from config.config import NOTICES_DB, ASSETS_DIR

# Verify login credentials
check_login_status()

# Configure page layout and style
init_page_config("Notices - Smart Campus AI", "🔔")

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
display_header("Campus Notice Board", "Stay updated with college notices, academic schedules, placements, and general announcements.")

# Load notices data
notices_data = load_json(NOTICES_DB).get("notices", [])

# Search and filter panel
col_search, col_filter = st.columns([2, 1])
with col_search:
    search_query = st.text_input("🔍 Search notices...", placeholder="Type title or keywords...").strip().lower()
with col_filter:
    category_filter = st.selectbox("📂 Filter by Category", ["All", "Academic", "Placement", "Events", "General"])

# Filter notices
filtered_notices = notices_data

if category_filter != "All":
    filtered_notices = [n for n in filtered_notices if n.get("category") == category_filter]

if search_query:
    filtered_notices = [
        n for n in filtered_notices
        if search_query in n.get("title", "").lower() or search_query in n.get("content", "").lower()
    ]

# Sort by ID descending (latest first)
filtered_notices = sorted(filtered_notices, key=lambda x: x.get("id", 0), reverse=True)

# Display Notices
st.markdown(f"#### 📄 Announcements ({len(filtered_notices)})")

if not filtered_notices:
    st.info("No notices found matching the criteria.")
else:
    for notice in filtered_notices:
        priority = notice.get("priority", "Medium")
        # Color coding for priority badges
        p_color = "#FF7675" if priority == "High" else ("#fed330" if priority == "Medium" else "#00CEC9")
        
        st.markdown(
            f"""
            <div class="glass-card" style="margin-bottom: 15px; padding: 20px;">
                <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;">
                    <span style="font-size: 0.85rem; color: #A0AEC0;">📅 {notice.get("date")} | 📂 {notice.get("category")}</span>
                    <span style="background-color: {p_color}22; color: {p_color}; border: 1px solid {p_color}44; font-size: 0.75rem; font-weight: 700; padding: 2px 10px; border-radius: 20px;">{priority} Priority</span>
                </div>
                <h3 style="color: white; margin: 10px 0 5px 0;">{notice.get("title")}</h3>
                <p style="color: #E2E8F0; font-size: 0.95rem; line-height: 1.5; margin: 5px 0 0 0;">{notice.get("content")}</p>
            </div>
            """,
            unsafe_allow_html=True
        )
