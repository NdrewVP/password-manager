import base64
import os
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

def generate_key(master_password: str, salt: bytes) -> bytes:
    """
    Derives a strong Encryption Key from the Master Password.
    Uses PBKDF2 algorithm with SHA256.
    """
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=480000, # Higher iteration count enhances resistance against brute-force attacks
    )
    key = base64.urlsafe_b64encode(kdf.derive(master_password.encode()))
    return key

def encrypt_data(data: str, key: bytes) -> bytes:
    """Encrypts plaintext data into encrypted ciphertext."""
    f = Fernet(key)
    return f.encrypt(data.encode())

def decrypt_data(encrypted_data: bytes, key: bytes) -> str:
    """Decrypts ciphertext back into plaintext string."""
    f = Fernet(key)
    return f.decrypt(encrypted_data).decode()