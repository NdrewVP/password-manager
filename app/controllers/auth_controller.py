import os
import hashlib
from app.utils.crypto_utils import generate_key
from app.models.db_manager import get_connection

def register_master_password(username: str, master_password: str) -> bool:
    """Register a new Master Password account."""
    if not username.strip() or not master_password.strip():
        return False

    conn = get_connection()
    cursor = conn.cursor()
    
    # Check if username is already taken
    cursor.execute("SELECT id FROM master_auth WHERE username = ?", (username,))
    if cursor.fetchone():
        conn.close()
        return False # Username already exists
        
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
    Verify login credentials based on username.
    Returns (encryption_key, user_id) tuple if successful.
    Returns (None, None) if verification fails.
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, salt, validation_hash FROM master_auth WHERE username = ?", (username,))
    record = cursor.fetchone()
    conn.close()
    
    if not record:
        return None, None # Username not found
        
    user_id = record[0]
    saved_salt = record[1]
    saved_validation_hash = record[2]
    
    attempted_key = generate_key(master_password, saved_salt)
    attempted_validation_hash = hashlib.sha256(attempted_key).digest()
    
    if attempted_validation_hash == saved_validation_hash:
        return attempted_key, user_id
    else:
        return None, None