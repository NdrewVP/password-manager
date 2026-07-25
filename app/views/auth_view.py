import customtkinter as ctk
from tkinter import messagebox
from app.controllers.auth_controller import register_master_password, login

class AuthWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Secure Password Manager")
        self.geometry("400x420")
        self.resizable(False, False)
        
        self.label = ctk.CTkLabel(self, text="Vault Authentication", font=ctk.CTkFont(size=22, weight="bold"))
        self.label.pack(pady=(30, 20))
        
        # Input Username Master
        self.user_entry = ctk.CTkEntry(self, placeholder_text="Username Master", width=250, height=40)
        self.user_entry.pack(pady=8)
        
        # Input Master Password
        self.pw_entry = ctk.CTkEntry(self, placeholder_text="Master Password", show="*", width=250, height=40)
        self.pw_entry.pack(pady=8)
        
        # Tombol Login
        self.login_btn = ctk.CTkButton(self, text="Buka Brankas (Login)", width=250, height=40, command=self.process_login)
        self.login_btn.pack(pady=12)
        
        # Tombol Registrasi
        self.reg_btn = ctk.CTkButton(self, text="Daftar Akun Baru", width=250, height=40, fg_color="transparent", border_width=2, text_color=("gray10", "#DCE4EE"), command=self.process_register)
        self.reg_btn.pack(pady=5)

    def process_login(self):
        username = self.user_entry.get().strip()
        pw = self.pw_entry.get()
        
        if not username or not pw:
            messagebox.showwarning("Peringatan", "Username dan Master Password wajib diisi!")
            return

        key, user_id = login(username, pw)
        
        if key and user_id:
            self.destroy() 
            from app.views.vault_view import VaultDashboard
            dashboard = VaultDashboard(username=username, user_id=user_id, encryption_key=key)
            dashboard.mainloop()
        else:
            messagebox.showerror("Akses Ditolak", "Username atau Master Password salah / belum terdaftar.")

    def process_register(self):
        username = self.user_entry.get().strip()
        pw = self.pw_entry.get()
        
        if not username or not pw:
            messagebox.showwarning("Peringatan", "Username dan Master Password wajib diisi!")
            return
            
        if len(pw) < 6:
            messagebox.showwarning("Peringatan", "Password minimal 6 karakter!")
            return
            
        if register_master_password(username, pw):
            messagebox.showinfo("Berhasil", f"Akun '{username}' berhasil didaftarkan! Silakan klik Buka Brankas.")
        else:
            messagebox.showwarning("Gagal", "Username sudah digunakan. Gunakan username lain.")