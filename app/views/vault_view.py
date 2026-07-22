import customtkinter as ctk
from tkinter import messagebox
from app.controllers.vault_controller import add_credential, get_credentials

class VaultDashboard(ctk.CTk):
    def __init__(self, encryption_key: bytes):
        super().__init__()
        
        self.encryption_key = encryption_key
        
        # Konfigurasi Jendela Utama Dashboard
        self.title("Secure Password Manager - Vault Dashboard")
        self.geometry("600x500")
        self.resizable(False, False)
        
        # --- FRAME KIRI: Form Tambah Kredensial ---
        self.left_frame = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.left_frame.pack(side="left", fill="y", padx=0, pady=0)
        
        self.lbl_title = ctk.CTkLabel(self.left_frame, text="Tambah Akun Baru", font=ctk.CTkFont(size=16, weight="bold"))
        self.lbl_title.pack(pady=(30, 20), padx=20)
        
        self.app_entry = ctk.CTkEntry(self.left_frame, placeholder_text="Nama App/Web", width=180)
        self.app_entry.pack(pady=10, padx=20)
        
        self.user_entry = ctk.CTkEntry(self.left_frame, placeholder_text="Username / Email", width=180)
        self.user_entry.pack(pady=10, padx=20)
        
        self.pass_entry = ctk.CTkEntry(self.left_frame, placeholder_text="Password", show="*", width=180)
        self.pass_entry.pack(pady=10, padx=20)
        
        self.save_btn = ctk.CTkButton(self.left_frame, text="Simpan ke Brankas", width=180, command=self.save_account)
        self.save_btn.pack(pady=(20, 10), padx=20)
        
        # --- FRAME KANAN: Daftar Kredensial (Tabel Sederhana) ---
        self.right_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.right_frame.pack(side="right", fill="both", expand=True, padx=20, pady=20)
        
        self.lbl_vault = ctk.CTkLabel(self.right_frame, text="Brankas Kredensial Tersimpan", font=ctk.CTkFont(size=16, weight="bold"))
        self.lbl_vault.pack(pady=(10, 15), anchor="w")
        
        # Area Scroll untuk menampilkan daftar akun
        self.scroll_frame = ctk.CTkScrollableFrame(self.right_frame, width=320, height=380)
        self.scroll_frame.pack(fill="both", expand=True)
        
        # Muat data awal ke layar
        self.refresh_vault_list()

    def refresh_vault_list(self):
        """Membersihkan dan memuat ulang daftar akun dari database yang sudah didekripsi."""
        # Hapus widget lama di dalam scroll frame
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
            
        # Ambil data terdekripsi via vault_controller
        credentials = get_credentials(self.encryption_key)
        
        if not credentials:
            lbl_empty = ctk.CTkLabel(self.scroll_frame, text="Brankas masih kosong.", text_color="gray")
            lbl_empty.pack(pady=20)
            return
            
        for item in credentials:
            card = ctk.CTkFrame(self.scroll_frame, fg_color=("gray85", "gray20"))
            card.pack(fill="x", pady=5, padx=5)
            
            info_text = f"App: {item['app']}\nUser: {item['username']}\nPass: {item['password']}"
            lbl_info = ctk.CTkLabel(card, text=info_text, justify="left", font=ctk.CTkFont(size=12))
            lbl_info.pack(side="left", padx=10, pady=10)

    def save_account(self):
        app_name = self.app_entry.get()
        username = self.user_entry.get()
        password = self.pass_entry.get()
        
        if not app_name or not username or not password:
            messagebox.showwarning("Peringatan", "Semua kolom wajib diisi!")
            return
            
        success = add_credential(app_name, username, password, self.encryption_key)
        if success:
            messagebox.showinfo("Berhasil", f"Kredensial untuk {app_name} berhasil diamankan!")
            # Bersihkan form
            self.app_entry.delete(0, 'end')
            self.user_entry.delete(0, 'end')
            self.pass_entry.delete(0, 'end')
            # Muat ulang daftar di layar
            self.refresh_vault_list()
        else:
            messagebox.showerror("Error", "Gagal menyimpan data ke database.")