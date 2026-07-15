import os

# Root Directories
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_DIR = os.path.join(BASE_DIR, "database")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

# JSON DB file paths
USERS_DB = os.path.join(DB_DIR, "users.json")
ATTENDANCE_DB = os.path.join(DB_DIR, "attendance.json")
EVENTS_DB = os.path.join(DB_DIR, "events.json")
NOTICES_DB = os.path.join(DB_DIR, "notices.json")
TIMETABLE_DB = os.path.join(DB_DIR, "timetable.json")
CAMPUS_DATA_DB = os.path.join(DB_DIR, "campus_data.json")
FEEDBACK_DB = os.path.join(DB_DIR, "feedback.json")

# Theme preferences
THEME = {
    "primary": "#6C5CE7",      # Modern Purple
    "secondary": "#00CEC9",    # Bright Teal/Cyan
    "background": "#0F0F1A",   # Very dark violet/blue
    "card_bg": "rgba(255, 255, 255, 0.05)", # Glassmorphism translucent card
    "text": "#E2E8F0"          # Light gray/white text
}
