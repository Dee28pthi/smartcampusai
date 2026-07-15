import streamlit as st
import os
from utils.helper import init_page_config, display_header, check_login_status, get_base64_image
from utils.validators import validate_mobile, validate_password
from utils.auth import update_user_profile, change_user_password
from config.config import ASSETS_DIR

# Verify login credentials
check_login_status()

# Configure page layout and style
init_page_config("Settings - Smart Campus AI", "⚙️")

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
display_header("System Settings", "Manage your student profile settings, update contact coordinates, or modify your authentication password.")

tab_profile, tab_security = st.tabs(["👤 Edit Profile", "🔒 Password & Security"])

# Tab 1: Edit Profile
with tab_profile:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("#### Update Personal Information")
    
    with st.form("edit_profile_form", clear_on_submit=False):
        name = st.text_input("Full Name", value=user.get("name")).strip()
        email = st.text_input("Email (Cannot be modified)", value=user.get("email"), disabled=True)
        mobile = st.text_input("Mobile Number", value=user.get("mobile")).strip()
        
        col_dept, col_year = st.columns(2)
        with col_dept:
            department = st.selectbox(
                "Department",
                ["Computer Science", "Electronics & Communication", "Mechanical Engineering", "Information Technology", "Civil Engineering"],
                index=["Computer Science", "Electronics & Communication", "Mechanical Engineering", "Information Technology", "Civil Engineering"].index(user.get("department", "Computer Science"))
            )
        with col_year:
            year = st.selectbox(
                "Year",
                ["1", "2", "3", "4"],
                index=["1", "2", "3", "4"].index(user.get("year", "1"))
            )
            
        update_btn = st.form_submit_button("Save Profile Changes", use_container_width=True)
        
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Process update
    if update_btn:
        if not name or not mobile:
            st.error("⚠️ Name and Mobile fields cannot be empty.")
        elif not validate_mobile(mobile):
            st.error("❌ Invalid Mobile Number. Must be exactly 10 digits.")
        else:
            success, msg = update_user_profile(user.get("email"), name, mobile, department, year)
            if success:
                st.success(f"🎉 {msg}")
                # Refresh session state user parameters
                user["name"] = name
                user["mobile"] = mobile
                user["department"] = department
                user["year"] = year
                st.session_state.user = user
                # Rerun to update sidebars immediately
                st.rerun()
            else:
                st.error(f"❌ {msg}")

# Tab 2: Security & Password Changes
with tab_security:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("#### Change Password")
    
    with st.form("change_password_form", clear_on_submit=True):
        current_password = st.text_input("Current Password", type="password")
        new_password = st.text_input("New Password", type="password", placeholder="Minimum 8 characters with numbers, capitals, symbols")
        confirm_password = st.text_input("Confirm New Password", type="password")
        
        change_pwd_btn = st.form_submit_button("Update Password", use_container_width=True)
        
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Process password change
    if change_pwd_btn:
        if not all([current_password, new_password, confirm_password]):
            st.error("⚠️ All password fields are required.")
        elif not validate_password(new_password):
            st.error(
                "❌ Password is too weak. Requirements:\n"
                "- Minimum 8 characters long\n"
                "- At least 1 uppercase and 1 lowercase letter\n"
                "- At least 1 number\n"
                "- At least 1 special character (e.g. @, $, !, %, *, #, ?, &, _)"
            )
        elif new_password != confirm_password:
            st.error("❌ New passwords do not match.")
        else:
            success, msg = change_user_password(user.get("email"), current_password, new_password)
            if success:
                st.success(f"🎉 {msg}")
            else:
                st.error(f"❌ {msg}")
