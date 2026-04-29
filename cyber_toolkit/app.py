import customtkinter as ctk

from modules.steganography import SteganographyModule
from modules.encryption import EncryptionModule
from modules.password_checker import PasswordCheckerModule
from modules.hash_generator import HashGeneratorModule
from modules.secure_notes import SecureNotesModule

# Configure overall application appearance
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class CyberToolkitApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Cyber Security Toolkit - Professional Dashboard")
        self.geometry("1000x700")
        self.minsize(900, 600)

        # Configuring 1 row and 2 columns for the root grid
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # ----------------- Navigation Sidebar -----------------
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(7, weight=1) # Spacer

        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="SecToolkit", font=ctk.CTkFont(size=24, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 30))

        # Buttons
        self.nav_btns = []
        
        self.btn_stego = ctk.CTkButton(self.sidebar_frame, text="Steganography", anchor="w", command=lambda: self.select_module("stego"))
        self.btn_stego.grid(row=1, column=0, padx=20, pady=10)

        self.btn_crypto = ctk.CTkButton(self.sidebar_frame, text="Encryption Tool", anchor="w", command=lambda: self.select_module("crypto"))
        self.btn_crypto.grid(row=2, column=0, padx=20, pady=10)

        self.btn_pwd = ctk.CTkButton(self.sidebar_frame, text="Password Checker", anchor="w", command=lambda: self.select_module("pwd"))
        self.btn_pwd.grid(row=3, column=0, padx=20, pady=10)

        self.btn_hash = ctk.CTkButton(self.sidebar_frame, text="Hash Generator", anchor="w", command=lambda: self.select_module("hash"))
        self.btn_hash.grid(row=4, column=0, padx=20, pady=10)

        self.btn_notes = ctk.CTkButton(self.sidebar_frame, text="Secure Notes", anchor="w", command=lambda: self.select_module("notes"))
        self.btn_notes.grid(row=5, column=0, padx=20, pady=10)

        # Status Bar / Exit
        self.status_bar_label = ctk.CTkLabel(self.sidebar_frame, text="Ready", text_color="gray")
        self.status_bar_label.grid(row=8, column=0, padx=20, pady=10)
        
        self.btn_exit = ctk.CTkButton(self.sidebar_frame, text="Exit", anchor="w", fg_color="transparent", border_width=2, hover_color="#c0392b", command=self.destroy)
        self.btn_exit.grid(row=9, column=0, padx=20, pady=20)

        # ----------------- Main Content Area -----------------
        self.main_container = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_container.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.main_container.grid_rowconfigure(0, weight=1)
        self.main_container.grid_columnconfigure(0, weight=1)

        # Initialize Modules
        self.modules = {
            "stego": SteganographyModule(self.main_container),
            "crypto": EncryptionModule(self.main_container),
            "pwd": PasswordCheckerModule(self.main_container),
            "hash": HashGeneratorModule(self.main_container),
            "notes": SecureNotesModule(self.main_container)
        }

        # Select first module default
        self.select_module("stego")

    def select_module(self, name):
        # Hide all modules
        for mod in self.modules.values():
            mod.grid_remove()
            
        # Update button colors
        self.btn_stego.configure(fg_color=["#3B8ED0", "#1F6AA5"] if name == "stego" else "transparent")
        self.btn_crypto.configure(fg_color=["#3B8ED0", "#1F6AA5"] if name == "crypto" else "transparent")
        self.btn_pwd.configure(fg_color=["#3B8ED0", "#1F6AA5"] if name == "pwd" else "transparent")
        self.btn_hash.configure(fg_color=["#3B8ED0", "#1F6AA5"] if name == "hash" else "transparent")
        self.btn_notes.configure(fg_color=["#3B8ED0", "#1F6AA5"] if name == "notes" else "transparent")

        # Show selected module
        self.modules[name].grid(row=0, column=0, sticky="nsew")
        self.status_bar_label.configure(text=f"Active: {name.upper()}")

if __name__ == "__main__":
    app = CyberToolkitApp()
    app.mainloop()
