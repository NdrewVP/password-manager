import customtkinter as ctk
from app.models.db_manager import setup_database
from app.views.auth_view import AuthView
from app.views.vault_view import VaultView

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
        self.show_auth_view()

    def show_auth_view(self):
        """Display Auth View inside the Main Window."""
        if self.current_view:
            self.current_view.destroy()

        self.current_view = AuthView(self.container, on_login_success=self.show_vault_view)
        self.current_view.pack(fill="both", expand=True)

    def show_vault_view(self, username: str, user_id: int, encryption_key: bytes):
        """Display Vault View inside the Main Window."""
        if self.current_view:
            self.current_view.destroy()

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