import base64
import os
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

def generate_key(master_password: str, salt: bytes) -> bytes:
    """
    Mengubah Master Password menjadi Kunci Enkripsi yang kuat.
    Menggunakan algoritma PBKDF2 dengan SHA256.
    """
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=480000, # Semakin besar, semakin kebal terhadap brute-force
    )
    key = base64.urlsafe_b64encode(kdf.derive(master_password.encode()))
    return key

def encrypt_data(data: str, key: bytes) -> bytes:
    """Mengenripsi teks biasa menjadi data rahasia (Ciphertext)."""
    f = Fernet(key)
    return f.encrypt(data.encode())

def decrypt_data(encrypted_data: bytes, key: bytes) -> str:
    """Membuka data rahasia kembali menjadi teks biasa."""
    f = Fernet(key)
    return f.decrypt(encrypted_data).decode()