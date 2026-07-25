import customtkinter as ctk
from tkinter import messagebox
from app.controllers.vault_controller import add_credential, get_credentials, delete_credential, update_credential

class VaultDashboard(ctk.CTk):
    def __init__(self, username: str, user_id: int, encryption_key: bytes):
        super().__init__()
        
        self.username = username
        self.user_id = user_id
        self.encryption_key = encryption_key
        
        self.title(f"Secure Password Manager - [{self.username}]")
        self.geometry("700x520")
        self.resizable(False, False)
        
        # --- FRAME KIRI: Form Tambah & Info User ---
        self.left_frame = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.left_frame.pack(side="left", fill="y", padx=0, pady=0)
        
        self.lbl_user = ctk.CTkLabel(self.left_frame, text=f"👤 {self.username}", font=ctk.CTkFont(size=14, weight="bold"))
        self.lbl_user.pack(pady=(20, 5), padx=20)
        
        self.logout_btn = ctk.CTkButton(self.left_frame, text="Logout", width=180, height=28, fg_color="#D32F2F", hover_color="#9A0007", command=self.process_logout)
        self.logout_btn.pack(pady=(0, 20), padx=20)
        
        self.sep = ctk.CTkFrame(self.left_frame, height=2, fg_color="gray30")
        self.sep.pack(fill="x", padx=10, pady=10)
        
        self.lbl_title = ctk.CTkLabel(self.left_frame, text="Tambah Akun Baru", font=ctk.CTkFont(size=14, weight="bold"))
        self.lbl_title.pack(pady=(10, 10), padx=20)
        
        self.app_entry = ctk.CTkEntry(self.left_frame, placeholder_text="Nama App/Web", width=180)
        self.app_entry.pack(pady=8, padx=20)
        
        self.user_entry = ctk.CTkEntry(self.left_frame, placeholder_text="Username / Email", width=180)
        self.user_entry.pack(pady=8, padx=20)
        
        self.pass_entry = ctk.CTkEntry(self.left_frame, placeholder_text="Password", show="*", width=180)
        self.pass_entry.pack(pady=8, padx=20)
        
        self.save_btn = ctk.CTkButton(self.left_frame, text="Simpan ke Brankas", width=180, command=self.save_account)
        self.save_btn.pack(pady=(15, 10), padx=20)
        
        # --- FRAME KANAN: Daftar Kredensial ---
        self.right_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.right_frame.pack(side="right", fill="both", expand=True, padx=20, pady=20)
        
        self.lbl_vault = ctk.CTkLabel(self.right_frame, text="Brankas Kredensial Tersimpan", font=ctk.CTkFont(size=16, weight="bold"))
        self.lbl_vault.pack(pady=(10, 15), anchor="w")
        
        self.scroll_frame = ctk.CTkScrollableFrame(self.right_frame, width=400, height=400)
        self.scroll_frame.pack(fill="both", expand=True)
        
        self.refresh_vault_list()

    def refresh_vault_list(self):
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
            
        credentials = get_credentials(self.user_id, self.encryption_key)
        
        if not credentials:
            lbl_empty = ctk.CTkLabel(self.scroll_frame, text="Brankas masih kosong.", text_color="gray")
            lbl_empty.pack(pady=20)
            return
            
        for item in credentials:
            card = ctk.CTkFrame(self.scroll_frame, fg_color=("gray85", "gray20"))
            card.pack(fill="x", pady=5, padx=5)
            
            # Informasi Kredensial (Kiri Card)
            info_text = f"App: {item['app']}\nUser: {item['username']}\nPass: {item['password']}"
            lbl_info = ctk.CTkLabel(card, text=info_text, justify="left", font=ctk.CTkFont(size=12))
            lbl_info.pack(side="left", padx=10, pady=10)
            
            # Sub-Frame Tombol Aksi (Kanan Card)
            action_frame = ctk.CTkFrame(card, fg_color="transparent")
            action_frame.pack(side="right", padx=10, pady=10)
            
            # Tombol Edit
            btn_edit = ctk.CTkButton(
                action_frame, text="Edit", width=60, height=28, 
                fg_color="#1976D2", hover_color="#115293",
                command=lambda item=item: self.open_edit_dialog(item)
            )
            btn_edit.pack(side="top", pady=2)
            
            # Tombol Hapus
            btn_delete = ctk.CTkButton(
                action_frame, text="Hapus", width=60, height=28, 
                fg_color="#D32F2F", hover_color="#9A0007",
                command=lambda item=item: self.delete_account(item)
            )
            btn_delete.pack(side="top", pady=2)

    def save_account(self):
        app_name = self.app_entry.get().strip()
        username = self.user_entry.get().strip()
        password = self.pass_entry.get()
        
        if not app_name or not username or not password:
            messagebox.showwarning("Peringatan", "Semua kolom wajib diisi!")
            return
            
        success = add_credential(self.user_id, app_name, username, password, self.encryption_key)
        if success:
            messagebox.showinfo("Berhasil", f"Kredensial untuk {app_name} berhasil diamankan!")
            self.app_entry.delete(0, 'end')
            self.user_entry.delete(0, 'end')
            self.pass_entry.delete(0, 'end')
            self.refresh_vault_list()
        else:
            messagebox.showerror("Error", "Gagal menyimpan data ke database.")

    def delete_account(self, item: dict):
        confirm = messagebox.askyesno("Konfirmasi Hapus", f"Apakah Anda yakin ingin menghapus akun '{item['app']}'?")
        if confirm:
            if delete_credential(item['id'], self.user_id):
                messagebox.showinfo("Berhasil", f"Kredensial {item['app']} berhasil dihapus!")
                self.refresh_vault_list()
            else:
                messagebox.showerror("Error", "Gagal menghapus kredensial.")

    def open_edit_dialog(self, item: dict):
        """Membuka pop-up window untuk mengubah data kredensial."""
        edit_window = ctk.CTkToplevel(self)
        edit_window.title(f"Edit - {item['app']}")
        edit_window.geometry("320x300")
        edit_window.resizable(False, False)
        edit_window.grab_set() # Memfokuskan pop-up
        
        lbl_title = ctk.CTkLabel(edit_window, text="Edit Kredensial", font=ctk.CTkFont(size=14, weight="bold"))
        lbl_title.pack(pady=(15, 10))
        
        app_entry = ctk.CTkEntry(edit_window, width=220)
        app_entry.pack(pady=6)
        app_entry.insert(0, item['app'])
        
        user_entry = ctk.CTkEntry(edit_window, width=220)
        user_entry.pack(pady=6)
        user_entry.insert(0, item['username'])
        
        pass_entry = ctk.CTkEntry(edit_window, width=220, show="*")
        pass_entry.pack(pady=6)
        pass_entry.insert(0, item['password'])
        
        def save_changes():
            new_app = app_entry.get().strip()
            new_user = user_entry.get().strip()
            new_pass = pass_entry.get()
            
            if not new_app or not new_user or not new_pass:
                messagebox.showwarning("Peringatan", "Semua kolom wajib diisi!", parent=edit_window)
                return
                
            if update_credential(item['id'], self.user_id, new_app, new_user, new_pass, self.encryption_key):
                messagebox.showinfo("Berhasil", "Kredensial berhasil diperbarui!", parent=edit_window)
                edit_window.destroy()
                self.refresh_vault_list()
            else:
                messagebox.showerror("Error", "Gagal memperbarui kredensial.", parent=edit_window)
                
        btn_save = ctk.CTkButton(edit_window, text="Simpan Perubahan", width=220, command=save_changes)
        btn_save.pack(pady=15)

    def process_logout(self):
        confirm = messagebox.askyesno("Konfirmasi Logout", "Apakah Anda yakin ingin keluar dari brankas?")
        if confirm:
            self.destroy()
            from app.views.auth_view import AuthWindow
            auth_app = AuthWindow()
            auth_app.mainloop()