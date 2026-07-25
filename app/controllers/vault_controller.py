from app.models.db_manager import get_connection
from app.utils.crypto_utils import encrypt_data, decrypt_data

def add_credential(user_id: int, app_name: str, username: str, password: str, key: bytes) -> bool:
    """Menyimpan kredensial baru khusus untuk user_id tertentu."""
    try:
        encrypted_password = encrypt_data(password, key)
        
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO vault (user_id, app_name, username, encrypted_password) VALUES (?, ?, ?, ?)",
            (user_id, app_name, username, encrypted_password)
        )
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error saat menyimpan kredensial: {e}")
        return False

def get_credentials(user_id: int, key: bytes) -> list:
    """Mengambil hanya kredensial milik user_id tertentu dan mendekripsinya."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, app_name, username, encrypted_password FROM vault WHERE user_id = ?", (user_id,))
    records = cursor.fetchall()
    conn.close()

    decrypted_vault = []
    for record in records:
        entry_id = record[0]
        app_name = record[1]
        username = record[2]
        encrypted_pw = record[3]
        
        try:
            decrypted_pw = decrypt_data(encrypted_pw, key)
            decrypted_vault.append({
                "id": entry_id, # Disimpan untuk kebutuhan Edit/Delete nanti
                "app": app_name,
                "username": username,
                "password": decrypted_pw
            })
        except Exception as e:
            print(f"Gagal mendekripsi password untuk {app_name}: {e}")
            
    return decrypted_vault

def delete_credential(entry_id: int, user_id: int) -> bool:
    """Menghapus data kredensial berdasarkan ID unik dan user_id pemilik."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM vault WHERE id = ? AND user_id = ?", (entry_id, user_id))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error saat menghapus kredensial: {e}")
        return False

def update_credential(entry_id: int, user_id: int, app_name: str, username: str, password: str, key: bytes) -> bool:
    """Memperbarui data kredensial (termasuk mengenkripsi ulang password baru)."""
    try:
        encrypted_password = encrypt_data(password, key)
        
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """UPDATE vault 
               SET app_name = ?, username = ?, encrypted_password = ? 
               WHERE id = ? AND user_id = ?""",
            (app_name, username, encrypted_password, entry_id, user_id)
        )
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error saat memperbarui kredensial: {e}")
        return False