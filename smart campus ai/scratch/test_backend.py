import sys
import logging
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.validators import validate_email, validate_password, validate_mobile, validate_student_id
from utils.auth import register_user, authenticate_user, update_user_profile, change_user_password
from utils.database import load_json, save_json
from config.config import USERS_DB, ATTENDANCE_DB

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("test_backend")

def test_validators():
    logger.info("Testing input validators...")
    assert validate_email("student@campus.edu") == True
    assert validate_email("invalid-email") == False
    
    assert validate_mobile("9876543210") == True
    assert validate_mobile("12345") == False
    
    assert validate_student_id("23CS101") == True
    assert validate_student_id("A") == False # Too short
    
    assert validate_password("Password123!") == True
    assert validate_password("weak") == False
    logger.info("✅ All input validators passed!")

def test_auth_flow():
    logger.info("Testing auth, register, and profile flows...")
    
    test_email = "test_student@campus.edu"
    test_pwd = "TestPassword123!"
    test_id = "TEST999"
    
    # 1. Clean up if test user exists from a previous run
    db = load_json(USERS_DB)
    users = db.get("users", [])
    db["users"] = [u for u in users if u.get("email") != test_email]
    save_json(USERS_DB, db)
    
    att_db = load_json(ATTENDANCE_DB)
    records = att_db.get("attendance", [])
    att_db["attendance"] = [r for r in records if r.get("student_id") != test_id]
    save_json(ATTENDANCE_DB, att_db)
    
    # 2. Test registration
    success, msg = register_user(
        name="Test Student",
        student_id=test_id,
        department="Computer Science",
        year="1",
        email=test_email,
        mobile="9999999999",
        password=test_pwd
    )
    assert success == True, f"Registration failed: {msg}"
    logger.info("✅ Registration logic passed!")
    
    # 3. Test duplicate registration check
    success, msg = register_user(
        name="Duplicate Student",
        student_id=test_id,
        department="Computer Science",
        year="1",
        email=test_email,
        mobile="9999999999",
        password=test_pwd
    )
    assert success == False, "Duplicate registration check failed (allowed registration)"
    logger.info("✅ Duplicate prevention passed!")
    
    # 4. Test authentication
    user = authenticate_user(test_email, test_pwd)
    assert user is not None, "Authentication failed for newly registered user"
    assert user.get("name") == "Test Student"
    logger.info("✅ Authentication logic passed!")
    
    # 5. Test update profile
    success, msg = update_user_profile(test_email, "Updated Test Student", "8888888888", "Information Technology", "2")
    assert success == True, f"Profile update failed: {msg}"
    
    user = authenticate_user(test_email, test_pwd)
    assert user.get("name") == "Updated Test Student"
    assert user.get("mobile") == "8888888888"
    assert user.get("department") == "Information Technology"
    assert user.get("year") == "2"
    logger.info("✅ Profile updates passed!")
    
    # 6. Test password change
    success, msg = change_user_password(test_email, test_pwd, "NewTestPassword123!")
    assert success == True, f"Password change failed: {msg}"
    
    # Verify login with old password fails
    assert authenticate_user(test_email, test_pwd) is None
    # Verify login with new password succeeds
    assert authenticate_user(test_email, "NewTestPassword123!") is not None
    logger.info("✅ Password changing flow passed!")
    
    # 7. Cleanup test data
    db = load_json(USERS_DB)
    db["users"] = [u for u in db.get("users", []) if u.get("email") != test_email]
    save_json(USERS_DB, db)
    
    att_db = load_json(ATTENDANCE_DB)
    att_db["attendance"] = [r for r in att_db.get("attendance", []) if r.get("student_id") != test_id]
    save_json(ATTENDANCE_DB, att_db)
    logger.info("✅ Cleaned up test entries successfully!")

if __name__ == "__main__":
    test_validators()
    test_auth_flow()
    logger.info("🎉 All backend unit tests passed successfully!")
