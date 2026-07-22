from app.models.db_manager import get_connection
from app.utils.crypto_utils import encrypt_data, decrypt_data

def add_credential(app_name: str, username: str, password: str, key: bytes) -> bool:
    """
    Mengenripsi password akun dan menyimpannya ke database.
    """
    try:
        # 1. Enkripsi password menggunakan kunci dari sesi login
        encrypted_password = encrypt_data(password, key)
        
        # 2. Simpan ke database
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO vault (app_name, username, encrypted_password) VALUES (?, ?, ?)",
            (app_name, username, encrypted_password)
        )
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error saat menyimpan kredensial: {e}")
        return False

def get_credentials(key: bytes) -> list:
    """
    Mengambil semua data kredensial dari database dan mendekripsi password-nya.
    Mengembalikan daftar dictionary (list of dicts).
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT app_name, username, encrypted_password FROM vault")
    records = cursor.fetchall()
    conn.close()

    decrypted_vault = []
    
    # Looping untuk mendekripsi setiap baris data
    for record in records:
        app_name = record[0]
        username = record[1]
        encrypted_pw = record[2]
        
        try:
            # Dekripsi password kembali ke teks biasa
            decrypted_pw = decrypt_data(encrypted_pw, key)
            
            # Masukkan ke dalam list
            decrypted_vault.append({
                "app": app_name,
                "username": username,
                "password": decrypted_pw
            })
        except Exception as e:
            print(f"Gagal mendekripsi password untuk {app_name}: {e}")
            
    return decrypted_vault