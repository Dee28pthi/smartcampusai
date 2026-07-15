import streamlit as st
import os
from datetime import datetime
from utils.helper import init_page_config, display_header, check_login_status, get_base64_image
from utils.database import load_json, save_json
from config.config import FEEDBACK_DB, ASSETS_DIR

# Verify login credentials
check_login_status()

# Configure page layout and style
init_page_config("Feedback - Smart Campus AI", "💬")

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
display_header("Student Feedback System", "We value your input. Share your thoughts, suggestions, or concerns regarding campus facilities.")

col1, col2 = st.columns([2, 1])

with col1:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("#### 📝 Submit Feedback")
    
    with st.form("feedback_form", clear_on_submit=True):
        name = st.text_input("Name", value=user.get("name"), disabled=True)
        email = st.text_input("Email", value=user.get("email"), disabled=True)
        
        rating = st.slider("Rating", min_value=1, max_value=5, value=5, help="Rate your campus experience from 1 (poor) to 5 (excellent)")
        category = st.selectbox("Category", ["Academics", "Hostel", "Canteen", "Sports & Recreation", "IT Support", "General Facilities"])
        
        message = st.text_area("Feedback Details", placeholder="Tell us what we can improve, or what you like...")
        
        submit_btn = st.form_submit_button("Submit Feedback", use_container_width=True)
        
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Save feedback on submission
    if submit_btn:
        if not message.strip():
            st.error("⚠️ Feedback details cannot be empty.")
        else:
            feedback_db = load_json(FEEDBACK_DB)
            feedback_list = feedback_db.get("feedback", [])
            
            # Create new feedback record
            new_fb = {
                "name": name,
                "email": email,
                "student_id": student_id,
                "rating": rating,
                "category": category,
                "feedback": message.strip(),
                "timestamp": datetime.now().strftime("%Y-%m-%d %I:%M %p")
            }
            
            feedback_list.append(new_fb)
            feedback_db["feedback"] = feedback_list
            
            if save_json(FEEDBACK_DB, feedback_db):
                st.success("🎉 Thank you! Your feedback has been recorded successfully.")
                st.balloons()
            else:
                st.error("Failed to submit feedback. Database issue.")

with col2:
    st.markdown("### 🏢 Facilities Support")
    st.markdown(
        """
        <div class="glass-card" style="padding: 18px;">
            <h4 style="color: white; margin-top: 0;">Need Immediate Help?</h4>
            <p style="font-size: 0.9rem; color: #E2E8F0;">If you are facing a critical system outage or facilities emergency, please reach out to the campus helpdesk directly.</p>
            <p style="font-size: 0.85rem; color: #A0AEC0; margin-top: 15px;">📞 <b>General Support:</b> +1-555-0199</p>
            <p style="font-size: 0.85rem; color: #A0AEC0;">📧 <b>IT ServiceDesk:</b> support@smartcampus.edu</p>
            <p style="font-size: 0.85rem; color: #A0AEC0;">🕒 <b>Hours:</b> 9:00 AM - 5:00 PM</p>
        </div>
        """,
        unsafe_allow_html=True
    )
