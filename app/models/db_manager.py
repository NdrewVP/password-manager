import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(BASE_DIR, 'data')
DB_PATH = os.path.join(DATA_DIR, 'password_manager.db')

def get_connection():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    return sqlite3.connect(DB_PATH)

def setup_database():
    conn = get_connection()
    cursor = conn.cursor()
    
    # 1. Master Auth Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS master_auth (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            salt BYTES NOT NULL,
            validation_hash BYTES NOT NULL
        )
    ''')
    
    # 2. Vault Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vault (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            app_name TEXT NOT NULL,
            username TEXT NOT NULL,
            encrypted_password BYTES NOT NULL,
            FOREIGN KEY (user_id) REFERENCES master_auth (id)
        )
    ''')
    
    conn.commit()
    conn.close()