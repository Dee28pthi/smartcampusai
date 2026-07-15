import streamlit as st
import os
from utils.helper import init_page_config, inject_background, get_base64_image
from utils.validators import validate_email, validate_password, validate_mobile, validate_student_id
from utils.auth import register_user
from config.config import ASSETS_DIR

# Initial page configurations
init_page_config("Register - Smart Campus AI", "🏫")

# Inject base64 background
inject_background(os.path.join(ASSETS_DIR, "background.jpg"))

# Main register column layout
col1, col2, col3 = st.columns([1, 2, 1])

with col2:
    st.markdown('<div style="height: 20px;"></div>', unsafe_allow_html=True)
    
    # Display logo
    logo_path = os.path.join(ASSETS_DIR, "logo.png")
    logo_base64 = get_base64_image(logo_path)
    if logo_base64:
        st.markdown(
            f'<div style="text-align: center; margin-bottom: 5px;"><img src="data:image/png;base64,{logo_base64}" style="width: 80px; height: 80px; object-fit: contain;"></div>',
            unsafe_allow_html=True
        )
    else:
        st.markdown('<div style="text-align: center; font-size: 2.5rem; margin-bottom: 5px;">🏫</div>', unsafe_allow_html=True)
        
    st.markdown('<h2 style="text-align: center; margin-top: 0; color: white;">Student Registration</h2>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; color: #A0AEC0; margin-bottom: 20px;">Create a new profile to access your campus dashboard</p>', unsafe_allow_html=True)
    
    # Glassmorphism card form
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    
    with st.form("register_form", clear_on_submit=False):
        name = st.text_input("Full Name", placeholder="John Doe").strip()
        student_id = st.text_input("Student ID (e.g. 23CS101)", placeholder="23CS101").strip()
        
        col_dept, col_year = st.columns([2, 1])
        with col_dept:
            department = st.selectbox(
                "Department",
                ["Computer Science", "Electronics & Communication", "Mechanical Engineering", "Information Technology", "Civil Engineering"]
            )
        with col_year:
            year = st.selectbox("Year", ["1", "2", "3", "4"])
            
        email = st.text_input("Email Address", placeholder="student@campus.edu").strip()
        mobile = st.text_input("Mobile Number (10 digits)", placeholder="9876543210").strip()
        
        pass_col, confirm_col = st.columns([1, 1])
        with pass_col:
            password = st.text_input("Password", type="password", placeholder="••••••••")
        with confirm_col:
            confirm_password = st.text_input("Confirm Password", type="password", placeholder="••••••••")
            
        submit_btn = st.form_submit_button("Register", use_container_width=True)
        
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Validation logic on form submission
    if submit_btn:
        if not all([name, student_id, email, mobile, password, confirm_password]):
            st.error("⚠️ All fields are required.")
        elif not validate_student_id(student_id):
            st.error("❌ Invalid Student ID format (3 to 15 alphanumeric characters).")
        elif not validate_email(email):
            st.error("❌ Invalid Email Address format.")
        elif not validate_mobile(mobile):
            st.error("❌ Invalid Mobile Number. Must be exactly 10 digits.")
        elif not validate_password(password):
            st.error(
                "❌ Password is too weak. Requirements:\n"
                "- Minimum 8 characters long\n"
                "- At least 1 uppercase and 1 lowercase letter\n"
                "- At least 1 number\n"
                "- At least 1 special character (e.g., @, $, !, %, *, #, ?, &, _)"
            )
        elif password != confirm_password:
            st.error("❌ Passwords do not match.")
        else:
            # Register user
            success, msg = register_user(name, student_id, department, year, email, mobile, password)
            if success:
                st.success(f"🎉 {msg}")
                st.info("Redirecting you to the Login screen...")
                # Sleep or pause briefly is not needed. Switch page immediately.
                st.switch_page("pages/Login.py")
            else:
                st.error(f"❌ {msg}")
                
    st.markdown('<div style="height: 10px;"></div>', unsafe_allow_html=True)
    
    # Back to login
    st.markdown('<p style="text-align: center; color: #A0AEC0; font-size: 0.95rem;">Already have an account?</p>', unsafe_allow_html=True)
    if st.button("Back to Login", use_container_width=True, type="secondary"):
        st.switch_page("pages/Login.py")
