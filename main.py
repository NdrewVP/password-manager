import customtkinter as ctk
from app.models.db_manager import setup_database
from app.views.auth_view import AuthWindow

def main():
    # 1. Pastikan tabel database siap saat aplikasi diklik
    setup_database()
    
    # 2. Mengatur tema aplikasi (Modern Dark Mode)
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    
    # 3. Menjalankan Jendela Login
    app = AuthWindow()
    app.mainloop()

if __name__ == "__main__":
    main()