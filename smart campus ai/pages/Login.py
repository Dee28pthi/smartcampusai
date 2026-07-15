import streamlit as st
import os
from utils.helper import init_page_config, inject_background, get_base64_image
from utils.auth import authenticate_user
from config.config import ASSETS_DIR

# Configure page layout and style
init_page_config("Login - Smart Campus AI", "🏫")

# Inject base64 background
inject_background(os.path.join(ASSETS_DIR, "background.jpg"))

# Create centered layout
col1, col2, col3 = st.columns([1, 2, 1])

with col2:
    st.markdown('<div style="height: 40px;"></div>', unsafe_allow_html=True)
    
    # Display logo
    logo_path = os.path.join(ASSETS_DIR, "logo.png")
    logo_base64 = get_base64_image(logo_path)
    if logo_base64:
        st.markdown(
            f'<div style="text-align: center; margin-bottom: 10px;"><img src="data:image/png;base64,{logo_base64}" style="width: 100px; height: 100px; object-fit: contain;"></div>',
            unsafe_allow_html=True
        )
    else:
        st.markdown('<div style="text-align: center; font-size: 3rem; margin-bottom: 10px;">🏫</div>', unsafe_allow_html=True)
        
    st.markdown('<h2 style="text-align: center; margin-top: 0; color: white; font-family: \'Outfit\', sans-serif;">Smart Campus AI</h2>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; color: #A0AEC0; margin-bottom: 25px; font-family: \'Outfit\', sans-serif;">Enter credentials to access the Smart Campus Portal</p>', unsafe_allow_html=True)
    
    # Glassmorphism container wrapper
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    
    with st.form("login_form", clear_on_submit=False):
        email = st.text_input("Email Address", placeholder="student@campus.edu", autocomplete="email").strip()
        password = st.text_input("Password", type="password", placeholder="••••••••", autocomplete="current-password")
        
        remember_me = st.checkbox("Remember Me")
        
        submit_btn = st.form_submit_button("Log In", use_container_width=True)
        
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Check login details on submit
    if submit_btn:
        if not email or not password:
            st.error("⚠️ Please fill in all fields.")
        else:
            user = authenticate_user(email, password)
            if user:
                # Set session variables
                st.session_state.logged_in = True
                st.session_state.user = user
                st.session_state.chat_history = [] # Reset chat history on new login
                
                st.success(f"👋 Welcome back, {user.get('name')}!")
                
                # Rerun to refresh navigation and route to Dashboard
                st.rerun()
            else:
                st.error("❌ Invalid Email or Password. Please try again.")
                
    st.markdown('<div style="height: 10px;"></div>', unsafe_allow_html=True)
    
    # Register navigation options
    st.markdown('<p style="text-align: center; color: #A0AEC0; font-size: 0.95rem;">New to Smart Campus?</p>', unsafe_allow_html=True)
    if st.button("Create Student Account", use_container_width=True, type="secondary"):
        st.switch_page("pages/Register.py")
