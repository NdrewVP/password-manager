import customtkinter as ctk
from tkinter import messagebox
from app.models.db_manager import setup_database
from app.views.auth_view import AuthView
from app.views.vault_view import VaultView

# 10 minutes in milliseconds (10 * 60 * 1000)
INACTIVITY_TIMEOUT_MS = 600000 

class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Secure Password Manager")
        self.geometry("800x550")
        self.minsize(750, 500)

        # Main Container
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True)

        self.current_view = None
        self.is_authenticated = False
        self._inactivity_job = None

        # Bind event listener to detect all user activity in the window
        self.bind_all("<Key>", self._reset_inactivity_timer)
        self.bind_all("<Button>", self._reset_inactivity_timer)
        self.bind_all("<Motion>", self._reset_inactivity_timer)

        self.show_auth_view()

    def _reset_inactivity_timer(self, event=None):
        """Resets inactivity timer whenever user activity occurs."""
        if self._inactivity_job:
            self.after_cancel(self._inactivity_job)
            self._inactivity_job = None

        # Timer only runs if user is currently authenticated
        if self.is_authenticated:
            self._inactivity_job = self.after(INACTIVITY_TIMEOUT_MS, self._trigger_auto_logout)

    def _trigger_auto_logout(self):
        """Executes auto-logout due to 10 minutes of inactivity."""
        if self.is_authenticated:
            self.is_authenticated = False
            self.show_auth_view()
            messagebox.showwarning(
                "Session Expired", 
                "You have been automatically logged out due to 10 minutes of inactivity."
            )

    def show_auth_view(self):
        """Display Auth View inside the Main Window."""
        self.is_authenticated = False
        if self._inactivity_job:
            self.after_cancel(self._inactivity_job)
            self._inactivity_job = None

        if self.current_view:
            self.current_view.destroy()

        self.current_view = AuthView(self.container, on_login_success=self.show_vault_view)
        self.current_view.pack(fill="both", expand=True)

    def show_vault_view(self, username: str, user_id: int, encryption_key: bytes):
        """Display Vault View inside the Main Window."""
        if self.current_view:
            self.current_view.destroy()

        self.is_authenticated = True
        self._reset_inactivity_timer() # Start inactivity timer upon successful login

        self.current_view = VaultView(
            self.container, 
            username=username, 
            user_id=user_id, 
            encryption_key=encryption_key, 
            on_logout=self.show_auth_view
        )
        self.current_view.pack(fill="both", expand=True)

def main():
    setup_database()
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("blue")

    app = MainWindow()
    app.mainloop()

if __name__ == "__main__":
    main()