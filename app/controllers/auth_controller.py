import os
import time
import hashlib
from app.utils.crypto_utils import generate_key
from app.models.db_manager import get_connection

# Memory tracker for failed login attempts per username
# Format: { username: {"failed_attempts": int, "lockout_until": float, "lockout_stage": int} }
_LOGIN_ATTEMPTS = {}

def get_lockout_duration(stage: int) -> int:
    """Returns lockout duration in seconds based on penalty stage."""
    durations = {
        1: 300,   # 5 minutes
        2: 600,   # 10 minutes
        3: 900,   # 15 minutes
        4: 1200,  # 20 minutes
        5: 1500,  # 25 minutes
    }
    return durations.get(stage, 1800) # Stage 6 and above remains 30 minutes (1800 seconds)

def check_login_lockout(username: str) -> tuple[bool, int]:
    """
    Checks if username is currently locked out due to too many failed attempts.
    Returns (is_locked, remaining_seconds).
    """
    user_tracker = _LOGIN_ATTEMPTS.get(username)
    if not user_tracker:
        return False, 0

    lockout_until = user_tracker.get("lockout_until", 0)
    now = time.time()

    if now < lockout_until:
        remaining_seconds = int(lockout_until - now)
        return True, remaining_seconds

    return False, 0

def register_master_password(username: str, master_password: str) -> bool:
    """Registers a new Master Password account."""
    if not username.strip() or not master_password.strip():
        return False

    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT id FROM master_auth WHERE username = ?", (username,))
    if cursor.fetchone():
        conn.close()
        return False
        
    salt = os.urandom(16)
    key = generate_key(master_password, salt)
    validation_hash = hashlib.sha256(key).digest()
    
    cursor.execute(
        "INSERT INTO master_auth (username, salt, validation_hash) VALUES (?, ?, ?)", 
        (username, salt, validation_hash)
    )
    conn.commit()
    conn.close()
    return True

def login(username: str, master_password: str):
    """
    Verifies login credentials with rate limiting for failed attempts.
    If locked, returns (None, None, "LOCKED:<seconds>").
    If login fails (wrong username or password), returns (None, None, "FAILED:<remaining_tries>").
    If successful, returns (encryption_key, user_id, "SUCCESS").
    """
    # 1. Check lockout status
    is_locked, remaining_seconds = check_login_lockout(username)
    if is_locked:
        return None, None, f"LOCKED:{remaining_seconds}"

    # Initialize tracker if not present
    if username not in _LOGIN_ATTEMPTS:
        _LOGIN_ATTEMPTS[username] = {"failed_attempts": 0, "lockout_until": 0, "lockout_stage": 0}

    user_tracker = _LOGIN_ATTEMPTS[username]

    # 2. Database Verification
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, salt, validation_hash FROM master_auth WHERE username = ?", (username,))
    record = cursor.fetchone()
    conn.close()

    authenticated = False
    attempted_key, user_id = None, None

    if record:
        user_id = record[0]
        saved_salt = record[1]
        saved_validation_hash = record[2]

        attempted_key = generate_key(master_password, saved_salt)
        attempted_validation_hash = hashlib.sha256(attempted_key).digest()

        if attempted_validation_hash == saved_validation_hash:
            authenticated = True

    # 3. Authentication Result
    if authenticated:
        # Reset tracker on successful login
        _LOGIN_ATTEMPTS.pop(username, None)
        return attempted_key, user_id, "SUCCESS"
    else:
        # Count failure (applies identically to non-existent usernames and wrong passwords to prevent user enumeration)
        user_tracker["failed_attempts"] += 1
        current_attempts = user_tracker["failed_attempts"]
        current_stage = user_tracker["lockout_stage"]

        # Determine max allowed attempts based on stage
        max_allowed = 8 if current_stage == 0 else 5

        if current_attempts >= max_allowed:
            # Increase penalty stage
            next_stage = current_stage + 1
            duration = get_lockout_duration(next_stage)
            
            user_tracker["lockout_until"] = time.time() + duration
            user_tracker["lockout_stage"] = next_stage
            user_tracker["failed_attempts"] = 0 # Reset count for next cycle
            
            return None, None, f"LOCKED:{duration}"
        else:
            remaining_tries = max_allowed - current_attempts
            return None, None, f"FAILED:{remaining_tries}"