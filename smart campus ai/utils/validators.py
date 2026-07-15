import re

def validate_email(email: str) -> bool:
    """Validate email format using Regex."""
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return bool(re.match(pattern, email))

def validate_password(password: str) -> bool:
    """
    Validate that password meets strong requirements:
    - At least 8 characters long
    - At least one uppercase letter
    - At least one lowercase letter
    - At least one digit
    - At least one special character (@$!%*#?&_)
    """
    if len(password) < 8:
        return False
    if not re.search(r"[A-Z]", password):
        return False
    if not re.search(r"[a-z]", password):
        return False
    if not re.search(r"[0-9]", password):
        return False
    if not re.search(r"[@$!%*#?&_]", password):
        return False
    return True

def validate_mobile(mobile: str) -> bool:
    """Validate 10-digit mobile numbers."""
    pattern = r"^[0-9]{10}$"
    return bool(re.match(pattern, mobile))

def validate_student_id(student_id: str) -> bool:
    """Validate student ID format (e.g., 23CS101)."""
    pattern = r"^[A-Za-z0-9-]{3,15}$"
    return bool(re.match(pattern, student_id))
