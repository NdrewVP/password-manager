import customtkinter as ctk
from tkinter import messagebox
from app.controllers.auth_controller import register_master_password, login

class AuthView(ctk.CTkFrame):
    def __init__(self, parent, on_login_success):
        super().__init__(parent, fg_color="transparent")
        self.on_login_success = on_login_success

        self.card = ctk.CTkFrame(self, width=380, height=440, corner_radius=16)
        self.card.place(relx=0.5, rely=0.5, anchor="center")
        self.card.pack_propagate(False)

        self.lbl_title = ctk.CTkLabel(
            self.card, 
            text="Vault Authentication", 
            font=ctk.CTkFont(size=22, weight="bold")
        )
        self.lbl_title.pack(pady=(35, 5))

        self.lbl_subtitle = ctk.CTkLabel(
            self.card, 
            text="Enter your master credentials", 
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        self.lbl_subtitle.pack(pady=(0, 25))

        self.user_entry = ctk.CTkEntry(
            self.card, 
            placeholder_text="Master Username", 
            width=280, 
            height=42,
            corner_radius=10
        )
        self.user_entry.pack(pady=8)

        self.pw_entry = ctk.CTkEntry(
            self.card, 
            placeholder_text="Master Password", 
            show="*", 
            width=280, 
            height=42,
            corner_radius=10
        )
        self.pw_entry.pack(pady=8)

        self.login_btn = ctk.CTkButton(
            self.card, 
            text="Unlock Vault", 
            width=280, 
            height=42, 
            corner_radius=10,
            font=ctk.CTkFont(size=14, weight="bold"),
            hover_color="#1565C0",
            command=self.process_login
        )
        self.login_btn.pack(pady=(20, 10))

        self.reg_btn = ctk.CTkButton(
            self.card, 
            text="Register New Account", 
            width=280, 
            height=38, 
            corner_radius=10,
            fg_color="transparent", 
            border_width=2, 
            text_color=("gray10", "#DCE4EE"),
            hover_color=("gray85", "gray25"),
            command=self.process_register
        )
        self.reg_btn.pack(pady=5)

    def process_login(self):
        username = self.user_entry.get().strip()
        pw = self.pw_entry.get()

        if not username or not pw:
            messagebox.showwarning("Warning", "Username and Master Password are required!")
            return

        key, user_id, status = login(username, pw)

        if status == "SUCCESS":
            self.on_login_success(username, user_id, key)
        elif status.startswith("LOCKED"):
            seconds = int(status.split(":")[1])
            minutes = max(1, seconds // 60)
            messagebox.showerror(
                "Access Locked", 
                f"Too many failed attempts!\nAccount is locked for {minutes} minute(s) ({seconds} seconds)."
            )
        elif status.startswith("FAILED"):
            tries_left = status.split(":")[1]
            messagebox.showerror(
                "Access Denied", 
                f"Invalid Username or Master Password!\nRemaining attempts before lockout: {tries_left} time(s)."
            )
        else:
            messagebox.showerror(
                "Access Denied", 
                "Invalid Username or Master Password!"
            )

    def process_register(self):
        username = self.user_entry.get().strip()
        pw = self.pw_entry.get()

        if not username or not pw:
            messagebox.showwarning("Warning", "Username and Master Password are required!")
            return

        if len(pw) < 6:
            messagebox.showwarning("Warning", "Password must be at least 6 characters long!")
            return

        if register_master_password(username, pw):
            messagebox.showinfo("Success", f"Account '{username}' registered successfully! Please log in.")
        else:
            messagebox.showwarning("Failed", "Username is already taken.")