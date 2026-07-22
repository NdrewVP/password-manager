import os
import hashlib
from app.utils.crypto_utils import generate_key
from app.models.db_manager import get_connection

def register_master_password(master_password: str) -> bool:
    """
    Mendaftarkan Master Password saat aplikasi pertama kali dijalankan.
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    # Cek apakah master password sudah pernah didaftarkan
    cursor.execute("SELECT id FROM master_auth LIMIT 1")
    if cursor.fetchone():
        conn.close()
        return False # Sudah terdaftar
        
    # 1. Buat salt acak
    salt = os.urandom(16)
    
    # 2. Buat Kunci Enkripsi menggunakan crypto_utils
    key = generate_key(master_password, salt)
    
    # 3. Buat Hash Validasi (Hash dari kunci agar kita bisa memverifikasi 
    # tanpa menyimpan kunci aslinya)
    validation_hash = hashlib.sha256(key).digest()
    
    # 4. Simpan salt dan validation_hash ke database
    cursor.execute(
        "INSERT INTO master_auth (salt, validation_hash) VALUES (?, ?)", 
        (salt, validation_hash)
    )
    conn.commit()
    conn.close()
    
    return True

def login(master_password: str) -> bytes:
    """
    Memverifikasi login. Jika benar, akan mengembalikan Kunci Enkripsi.
    Jika salah, mengembalikan None.
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT salt, validation_hash FROM master_auth LIMIT 1")
    record = cursor.fetchone()
    conn.close()
    
    if not record:
        return None # Belum ada akun terdaftar
        
    saved_salt = record[0]
    saved_validation_hash = record[1]
    
    # 1. Coba generate kunci dengan input password dan salt dari database
    attempted_key = generate_key(master_password, saved_salt)
    
    # 2. Buat hash dari kunci percobaan tersebut
    attempted_validation_hash = hashlib.sha256(attempted_key).digest()
    
    # 3. Bandingkan! Jika cocok, password benar.
    if attempted_validation_hash == saved_validation_hash:
        return attempted_key # Kunci ini akan dipakai untuk enkripsi/dekripsi brankas
    else:
        return None