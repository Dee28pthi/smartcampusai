# Smart Campus AI

Smart Campus AI is a production-ready, beautiful, and secure web application for campus management and student analytics. The application uses Streamlit for the frontend, Python for backend logic, a JSON Database for data persistence, bcrypt for password hashing, and the Gemini API for a campus-aware AI assistant.

## Features

- **Auth & Session Management**: Secure user registration and login with bcrypt-hashed passwords. Session routing ensures pages are protected.
- **Interactive Dashboard**: Modern widgets showing attendance, schedules, events, notices, and dynamic charts (Plotly).
- **Gemini AI Assistant**: An AI chat interface pre-seeded with campus schedules, details, and guidelines (grounded using local context).
- **Attendance Tracker**: Visual monthly calendars and subject breakdown stats, warnings for attendance under 75%.
- **Timetable View**: Highlights current class based on local system time.
- **Notice Board & Events Feed**: Categorized searchable notifications and registration details for upcoming events.
- **Feedback & Settings**: Stars feedback and settings updates (password changes, profile updates).

## Installation

1. Clone the repository and navigate to the project directory:
   ```bash
   cd smart-campus-ai
   ```

2. Install the required Python packages:
   ```bash
   pip install -r requirements.txt
   ```

3. Create a `.env` file in the root directory (already generated) and add your Gemini API key:
   ```env
   GEMINI_API_KEY=YOUR_GEMINI_API_KEY_HERE
   ```

## Running the Application

Launch the Streamlit server using:
```bash
streamlit run app.py
```

## Directory Structure

```
smart-campus-ai/
│
├── app.py
├── requirements.txt
├── .env
├── .gitignore
├── README.md
│
├── assets/
│   ├── logo.png
│   ├── background.jpg
│   └── style.css
│
├── database/
│   ├── users.json
│   ├── campus_data.json
│   └── feedback.json
│   ├── attendance.json
│   ├── events.json
│   ├── notices.json
│   └── timetable.json
│
├── pages/
│   ├── Login.py
│   ├── Register.py
│   ├── Dashboard.py
│   ├── AI_Assistant.py
│   ├── Attendance.py
│   ├── Events.py
│   ├── Notices.py
│   ├── Timetable.py
│   ├── Feedback.py
│   └── Settings.py
│
├── utils/
│   ├── auth.py
│   ├── database.py
│   ├── helper.py
│   ├── ai.py
│   └── validators.py
│
└── config/
    └── config.py
```
