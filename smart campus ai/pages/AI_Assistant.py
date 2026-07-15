import streamlit as st
import os
from utils.helper import init_page_config, display_header, check_login_status, get_base64_image
from utils.ai import get_chat_response, model_ready
from config.config import ASSETS_DIR

# Verify login credentials
check_login_status()

# Configure page layout and style
init_page_config("AI Assistant - Smart Campus AI", "🤖")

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
display_header("AI Campus Assistant", "Ask questions about college timings, examinations, timetable, HODs, library rules, or placement drives.")

# Inform user if API Key is not set up
if not model_ready:
    st.warning(
        "⚠️ **Gemini API Key is missing or invalid!**\n\n"
        "To make this AI assistant interactive, you must add your API key to the `.env` file in the root folder of the project:\n"
        "```env\n"
        "GEMINI_API_KEY=YOUR_ACTUAL_API_KEY\n"
        "```\n"
        "You can get a free key from [Google AI Studio](https://aistudio.google.com/)."
    )

# Display helper suggestions cards for students
st.markdown("##### 💡 Try asking:")
col_s1, col_s2, col_s3 = st.columns(3)
with col_s1:
    if st.button("❓ What are the library hours?", use_container_width=True):
        st.session_state.suggested_prompt = "What are the library hours?"
with col_s2:
    if st.button("❓ Who is the HOD of the CSE department?", use_container_width=True):
        st.session_state.suggested_prompt = "Who is the HOD of the CSE department?"
with col_s3:
    if st.button("❓ What is my class schedule for Monday?", use_container_width=True):
        st.session_state.suggested_prompt = "What is my class schedule for Monday?"

st.markdown("---")

# Render chat history from session state
for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Capture student query (either input or button trigger)
user_query = st.chat_input("Ask anything about the campus...")

# Check if a suggestion button was pressed
if st.session_state.get("suggested_prompt"):
    user_query = st.session_state.suggested_prompt
    del st.session_state.suggested_prompt

if user_query:
    # Display user query
    with st.chat_message("user"):
        st.markdown(user_query)
    
    st.session_state.chat_history.append({"role": "user", "content": user_query})
    
    # Generate bot response
    with st.chat_message("assistant"):
        with st.spinner("Analyzing campus archives..."):
            response = get_chat_response(
                prompt=user_query, 
                chat_history=st.session_state.chat_history[:-1], # pass previous history excluding the current query
                student_info=user
            )
            st.markdown(response)
            
    st.session_state.chat_history.append({"role": "assistant", "content": response})
    st.rerun() # Refresh layout to scroll properly
