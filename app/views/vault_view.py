import customtkinter as ctk
from tkinter import messagebox
from app.controllers.vault_controller import add_credential, get_credentials, delete_credential, update_credential

class VaultView(ctk.CTkFrame):
    def __init__(self, parent, username: str, user_id: int, encryption_key: bytes, on_logout):
        super().__init__(parent, fg_color="transparent")

        self.username = username
        self.user_id = user_id
        self.encryption_key = encryption_key
        self.on_logout = on_logout

        # --- MAIN LAYOUT ---
        # Left Panel (Sidebar / Form)
        self.sidebar = ctk.CTkFrame(self, width=240, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Header Sidebar: Profile Info
        self.lbl_user = ctk.CTkLabel(
            self.sidebar, 
            text=f"User: {self.username}", 
            font=ctk.CTkFont(size=15, weight="bold")
        )
        self.lbl_user.pack(pady=(25, 10), padx=20, anchor="w")

        # Theme Switcher (Segmented Button Toggle: Kiri Dark, Kanan Light)
        self.theme_toggle = ctk.CTkSegmentedButton(
            self.sidebar,
            values=["Dark", "Light"],
            width=200,
            height=30,
            command=self.change_theme
        )
        # Set initial value based on active mode
        current_mode = "Dark" if ctk.get_appearance_mode() == "Dark" else "Light"
        self.theme_toggle.set(current_mode)
        self.theme_toggle.pack(pady=(0, 15), padx=20)

        # Separator Line
        ctk.CTkFrame(self.sidebar, height=2, fg_color=("gray70", "gray30")).pack(fill="x", padx=15, pady=5)

        # Add Credential Form
        self.lbl_form = ctk.CTkLabel(
            self.sidebar, 
            text="Add Account", 
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.lbl_form.pack(pady=(15, 10), padx=20, anchor="w")

        self.app_entry = ctk.CTkEntry(self.sidebar, placeholder_text="App / Website Name", width=200, height=36, corner_radius=8)
        self.app_entry.pack(pady=6, padx=20)

        self.user_entry = ctk.CTkEntry(self.sidebar, placeholder_text="Username / Email", width=200, height=36, corner_radius=8)
        self.user_entry.pack(pady=6, padx=20)

        self.pass_entry = ctk.CTkEntry(self.sidebar, placeholder_text="Password", show="*", width=200, height=36, corner_radius=8)
        self.pass_entry.pack(pady=6, padx=20)

        self.save_btn = ctk.CTkButton(
            self.sidebar, 
            text="Save", 
            width=200, 
            height=36, 
            corner_radius=8,
            font=ctk.CTkFont(weight="bold"),
            command=self.save_account
        )
        self.save_btn.pack(pady=(15, 10), padx=20)

        # Logout Button
        self.logout_btn = ctk.CTkButton(
            self.sidebar, 
            text="Logout", 
            width=200, 
            height=32, 
            corner_radius=8,
            fg_color="#D32F2F", 
            hover_color="#9A0007",
            command=self.process_logout
        )
        self.logout_btn.pack(side="bottom", pady=20, padx=20)

        # --- RIGHT PANEL (Credential List) ---
        self.main_content = ctk.CTkFrame(self, fg_color="transparent")
        self.main_content.pack(side="right", fill="both", expand=True, padx=20, pady=20)

        self.lbl_vault = ctk.CTkLabel(
            self.main_content, 
            text="Credential Vault", 
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.lbl_vault.pack(pady=(0, 15), anchor="w")

        self.scroll_frame = ctk.CTkScrollableFrame(self.main_content, corner_radius=12)
        self.scroll_frame.pack(fill="both", expand=True)

        self.modal_overlay = None
        self.refresh_vault_list()

    def change_theme(self, choice: str):
        if choice == "Dark":
            ctk.set_appearance_mode("Dark")
        else:
            ctk.set_appearance_mode("Light")

    def refresh_vault_list(self):
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        credentials = get_credentials(self.user_id, self.encryption_key)

        if not credentials:
            lbl_empty = ctk.CTkLabel(self.scroll_frame, text="No stored credentials yet.", text_color="gray")
            lbl_empty.pack(pady=30)
            return

        for item in credentials:
            card = ctk.CTkFrame(self.scroll_frame, corner_radius=10)
            card.pack(fill="x", pady=6, padx=5)

            info_frame = ctk.CTkFrame(card, fg_color="transparent")
            info_frame.pack(side="left", padx=15, pady=12)

            lbl_app = ctk.CTkLabel(info_frame, text=item['app'], font=ctk.CTkFont(size=14, weight="bold"))
            lbl_app.pack(anchor="w")

            lbl_details = ctk.CTkLabel(
                info_frame, 
                text=f"User: {item['username']}  |  Pass: {item['password']}", 
                font=ctk.CTkFont(size=12),
                text_color="gray"
            )
            lbl_details.pack(anchor="w")

            action_frame = ctk.CTkFrame(card, fg_color="transparent")
            action_frame.pack(side="right", padx=15, pady=12)

            btn_edit = ctk.CTkButton(
                action_frame, text="Edit", width=55, height=28, corner_radius=6,
                fg_color="#1976D2", hover_color="#115293",
                command=lambda item=item: self.open_inwindow_modal(item)
            )
            btn_edit.pack(side="left", padx=3)

            btn_delete = ctk.CTkButton(
                action_frame, text="Delete", width=55, height=28, corner_radius=6,
                fg_color="#D32F2F", hover_color="#9A0007",
                command=lambda item=item: self.delete_account(item)
            )
            btn_delete.pack(side="left", padx=3)

    def save_account(self):
        app_name = self.app_entry.get().strip()
        username = self.user_entry.get().strip()
        password = self.pass_entry.get()

        if not app_name or not username or not password:
            messagebox.showwarning("Warning", "All fields are required!")
            return

        if add_credential(self.user_id, app_name, username, password, self.encryption_key):
            self.app_entry.delete(0, 'end')
            self.user_entry.delete(0, 'end')
            self.pass_entry.delete(0, 'end')
            self.refresh_vault_list()
        else:
            messagebox.showerror("Error", "Failed to save data.")

    def delete_account(self, item: dict):
        if messagebox.askyesno("Confirmation", f"Delete account '{item['app']}'?"):
            if delete_credential(item['id'], self.user_id):
                self.refresh_vault_list()

    def open_inwindow_modal(self, item: dict):
        if self.modal_overlay:
            self.modal_overlay.destroy()

        self.modal_overlay = ctk.CTkFrame(self, fg_color=("#212121", "#121212"), corner_radius=0)
        self.modal_overlay.place(relx=0, rely=0, relwidth=1, relheight=1)

        modal_card = ctk.CTkFrame(self.modal_overlay, width=320, height=320, corner_radius=14)
        modal_card.place(relx=0.5, rely=0.5, anchor="center")
        modal_card.pack_propagate(False)

        lbl_title = ctk.CTkLabel(modal_card, text="Edit Credential", font=ctk.CTkFont(size=16, weight="bold"))
        lbl_title.pack(pady=(20, 15))

        app_entry = ctk.CTkEntry(modal_card, width=240, height=36, corner_radius=8)
        app_entry.pack(pady=6)
        app_entry.insert(0, item['app'])

        user_entry = ctk.CTkEntry(modal_card, width=240, height=36, corner_radius=8)
        user_entry.pack(pady=6)
        user_entry.insert(0, item['username'])

        pass_entry = ctk.CTkEntry(modal_card, width=240, height=36, show="*", corner_radius=8)
        pass_entry.pack(pady=6)
        pass_entry.insert(0, item['password'])

        btn_frame = ctk.CTkFrame(modal_card, fg_color="transparent")
        btn_frame.pack(pady=20)

        def save_changes():
            new_app = app_entry.get().strip()
            new_user = user_entry.get().strip()
            new_pass = pass_entry.get()

            if update_credential(item['id'], self.user_id, new_app, new_user, new_pass, self.encryption_key):
                self.close_modal()
                self.refresh_vault_list()

        btn_save = ctk.CTkButton(btn_frame, text="Save", width=115, height=34, corner_radius=8, command=save_changes)
        btn_save.pack(side="left", padx=5)

        btn_cancel = ctk.CTkButton(
            btn_frame, text="Cancel", width=115, height=34, corner_radius=8, 
            fg_color="gray", hover_color="gray30", 
            command=self.close_modal
        )
        btn_cancel.pack(side="left", padx=5)

    def close_modal(self):
        if self.modal_overlay:
            self.modal_overlay.destroy()
            self.modal_overlay = None

    def process_logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to log out?"):
            self.on_logout()