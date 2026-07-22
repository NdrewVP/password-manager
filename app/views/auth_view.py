import customtkinter as ctk
from tkinter import messagebox
from app.controllers.auth_controller import register_master_password, login

class AuthWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Konfigurasi Jendela Utama
        self.title("Secure Password Manager")
        self.geometry("400x350")
        self.resizable(False, False)
        
        # Teks Judul
        self.label = ctk.CTkLabel(self, text="Vault Authentication", font=ctk.CTkFont(size=22, weight="bold"))
        self.label.pack(pady=(40, 20))
        
        # Input Master Password
        self.pw_entry = ctk.CTkEntry(self, placeholder_text="Master Password", show="*", width=250, height=40)
        self.pw_entry.pack(pady=10)
        
        # Tombol Login
        self.login_btn = ctk.CTkButton(self, text="Buka Brankas (Login)", width=250, height=40, command=self.process_login)
        self.login_btn.pack(pady=10)
        
        # Tombol Registrasi (Garis luar saja / Outline)
        self.reg_btn = ctk.CTkButton(self, text="Daftar Baru", width=250, height=40, fg_color="transparent", border_width=2, text_color=("gray10", "#DCE4EE"), command=self.process_register)
        self.reg_btn.pack(pady=10)

    def process_login(self):
        pw = self.pw_entry.get()
        key = login(pw)
        
        if key:
            # Tutup jendela login
            self.destroy() 
            
            # Buka Dashboard Utama dengan membawa Kunci Enkripsi
            from app.views.vault_view import VaultDashboard
            dashboard = VaultDashboard(key)
            dashboard.mainloop()
        else:
            messagebox.showerror("Akses Ditolak", "Master Password salah atau belum terdaftar.")

    def process_register(self):
        pw = self.pw_entry.get()
        if len(pw) < 6:
            messagebox.showwarning("Peringatan", "Keamanan lemah! Password minimal 6 karakter.")
            return
            
        if register_master_password(pw):
            messagebox.showinfo("Berhasil", "Master Password berhasil didaftarkan! Silakan klik Buka Brankas.")
        else:
            messagebox.showwarning("Gagal", "Master password sudah pernah didaftarkan sebelumnya.")