import bcrypt
from typing import Dict, Any, Optional, Tuple
from utils.database import load_json, save_json
from config.config import USERS_DB, ATTENDANCE_DB

def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def verify_password(password: str, hashed_password: str) -> bool:
    """Verify a password against a hash."""
    try:
        return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))
    except Exception:
        return False

def authenticate_user(email: str, password: str) -> Optional[Dict[str, Any]]:
    """
    Authenticate user credentials against the database.
    Returns the user data if successful, else None.
    """
    db = load_json(USERS_DB)
    users = db.get("users", [])
    
    for user in users:
        if user.get("email").strip().lower() == email.strip().lower():
            if verify_password(password, user.get("password")):
                return user
    return None

def register_user(
    name: str,
    student_id: str,
    department: str,
    year: str,
    email: str,
    mobile: str,
    password: str
) -> Tuple[bool, str]:
    """
    Register a new user, hash password, and initialize their mock attendance records.
    Returns (success, message).
    """
    db = load_json(USERS_DB)
    users = db.get("users", [])
    
    # Check duplicate email
    for user in users:
        if user.get("email").strip().lower() == email.strip().lower():
            return False, "An account with this email already exists."
        if user.get("student_id").strip().upper() == student_id.strip().upper():
            return False, "An account with this Student ID already exists."
            
    # Hash password
    hashed_pwd = hash_password(password)
    
    # Create new user record
    new_user = {
        "id": len(users) + 1,
        "name": name.strip(),
        "student_id": student_id.strip().upper(),
        "department": department.strip(),
        "year": year.strip(),
        "email": email.strip().lower(),
        "mobile": mobile.strip(),
        "password": hashed_pwd
    }
    
    users.append(new_user)
    db["users"] = users
    
    if save_json(USERS_DB, db):
        # Initialize mock attendance for the registered student
        init_attendance_for_student(student_id.strip().upper())
        return True, "Registration successful! You can now log in."
    else:
        return False, "Database save failed. Please try again."

def init_attendance_for_student(student_id: str) -> None:
    """Initialize mock attendance records for a new student."""
    attendance_db = load_json(ATTENDANCE_DB)
    records = attendance_db.get("attendance", [])
    
    # Check if student already has attendance
    for record in records:
        if record.get("student_id") == student_id:
            return
            
    # Default mock attendance
    new_record = {
        "student_id": student_id,
        "subjects": {
            "Mathematics": 82,
            "Python Programming": 88,
            "DBMS": 76,
            "Computer Networks": 68,  # Under 75% for warning demonstration
            "Machine Learning": 74   # Under 75% for warning demonstration
        },
        "monthly_history": {
            "January": 80,
            "February": 85,
            "March": 79,
            "April": 74,
            "May": 70,
            "June": 78
        }
    }
    records.append(new_record)
    attendance_db["attendance"] = records
    save_json(ATTENDANCE_DB, attendance_db)

def update_user_profile(
    email: str,
    name: str,
    mobile: str,
    department: str,
    year: str
) -> Tuple[bool, str]:
    """Update profile details of an existing user."""
    db = load_json(USERS_DB)
    users = db.get("users", [])
    
    for user in users:
        if user.get("email").strip().lower() == email.strip().lower():
            user["name"] = name.strip()
            user["mobile"] = mobile.strip()
            user["department"] = department.strip()
            user["year"] = year.strip()
            
            db["users"] = users
            if save_json(USERS_DB, db):
                return True, "Profile updated successfully!"
            return False, "Failed to save profile updates."
            
    return False, "User not found."

def change_user_password(
    email: str,
    current_password: str,
    new_password: str
) -> Tuple[bool, str]:
    """Verify current password and set new hashed password."""
    db = load_json(USERS_DB)
    users = db.get("users", [])
    
    for user in users:
        if user.get("email").strip().lower() == email.strip().lower():
            if not verify_password(current_password, user.get("password")):
                return False, "Incorrect current password."
                
            user["password"] = hash_password(new_password)
            db["users"] = users
            if save_json(USERS_DB, db):
                return True, "Password updated successfully!"
            return False, "Failed to save new password."
            
    return False, "User not found."
