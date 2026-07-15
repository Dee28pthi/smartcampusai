import streamlit as st
import os
import base64
from config.config import THEME

def get_base64_image(image_path: str) -> str:
    """Read a local file and return its base64 string representation."""
    if not os.path.exists(image_path):
        return ""
    try:
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode()
    except Exception:
        return ""

def inject_background(image_path: str):
    """Encodes the background image to base64 and injects it as styled CSS."""
    bin_str = get_base64_image(image_path)
    if bin_str:
        st.markdown(
            f"""
            <style>
            [data-testid="stAppViewContainer"] {{
                background-image: linear-gradient(135deg, rgba(15, 15, 26, 0.95) 30%, rgba(30, 15, 60, 0.9) 100%), url("data:image/png;base64,{bin_str}");
                background-size: cover;
                background-position: center;
                background-attachment: fixed;
            }}
            </style>
            """,
            unsafe_allow_html=True
        )


def init_page_config(title: str = "Smart Campus AI", icon: str = "🏫"):
    """
    Initialize the Streamlit page configuration, including standard layouts 
    and inserting global styling scripts.
    """
    st.set_page_config(
        page_title=title,
        page_icon=icon,
        layout="wide",
        initial_sidebar_state="expanded"
    )
    inject_custom_css()

def inject_custom_css():
    """Reads style.css and injects it into the Streamlit app header."""
    css_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "style.css")
    if os.path.exists(css_path):
        try:
            with open(css_path, "r", encoding="utf-8") as f:
                css_content = f.read()
            st.markdown(f"<style>{css_content}</style>", unsafe_allow_html=True)
        except Exception as e:
            # Fallback inline minimal CSS in case of reading issue
            pass
    
    # Also inject Google Font Link
    st.markdown(
        '<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap" rel="stylesheet">',
        unsafe_allow_html=True
    )

def render_glass_card(title: str, content: str, icon: str = "", footer: str = "") -> str:
    """Returns HTML for a glassmorphism dashboard card."""
    icon_html = f'<div class="card-icon">{icon}</div>' if icon else ""
    footer_html = f'<div class="card-footer">{footer}</div>' if footer else ""
    
    card_html = f"""
    <div class="glass-card">
        {icon_html}
        <div class="card-content">
            <h3 class="card-title">{title}</h3>
            <p class="card-text">{content}</p>
            {footer_html}
        </div>
    </div>
    """
    return card_html

def display_header(title: str, subtitle: str = ""):
    """Renders a standard beautifully formatted header banner on pages."""
    subtitle_html = f'<p class="page-subtitle">{subtitle}</p>' if subtitle else ""
    st.markdown(
        f"""
        <div class="page-header-container">
            <h1 class="page-title">{title}</h1>
            {subtitle_html}
            <div class="header-accent-bar"></div>
        </div>
        """,
        unsafe_allow_html=True
    )

def check_login_status():
    """Ensure the user is logged in, else reroute them to the Login page."""
    if not st.session_state.get("logged_in", False):
        st.warning("🔒 Access Denied. Please log in first.")
        st.switch_page("pages/Login.py")
        st.stop()
