import sqlite3
import os

# Menentukan jalur (path) agar file database selalu tersimpan di folder 'data'
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(BASE_DIR, 'data')
DB_PATH = os.path.join(DATA_DIR, 'password_manager.db')

def get_connection():
    """Membuka koneksi ke database SQLite. Otomatis membuat folder jika belum ada."""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    return sqlite3.connect(DB_PATH)

def setup_database():
    """Membuat struktur tabel (schema) jika database baru pertama kali dijalankan."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Tabel untuk verifikasi Master Password
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS master_auth (
            id INTEGER PRIMARY KEY,
            salt BYTES NOT NULL,
            validation_hash BYTES NOT NULL
        )
    ''')
    
    # Tabel untuk menyimpan kredensial akun-akun (Brankas Utama)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vault (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            app_name TEXT NOT NULL,
            username TEXT NOT NULL,
            encrypted_password BYTES NOT NULL
        )
    ''')
    
    conn.commit()
    conn.close()
    print("Database berhasil di-setup dan siap digunakan!")