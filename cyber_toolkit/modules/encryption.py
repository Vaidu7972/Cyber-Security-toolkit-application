import customtkinter as ctk
import base64
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.fernet import Fernet
import os

class EncryptionModule(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, corner_radius=0, fg_color="transparent")
        
        self.grid_columnconfigure(0, weight=1)
        
        self.title_label = ctk.CTkLabel(self, text="Encryption / Decryption (AES)", font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="nw")
        
        self.key_entry = ctk.CTkEntry(self, show="*", placeholder_text="Enter Secret Key / Password")
        self.key_entry.grid(row=1, column=0, padx=20, pady=5, sticky="ew")
        
        self.input_label = ctk.CTkLabel(self, text="Input Data:")
        self.input_label.grid(row=2, column=0, padx=20, sticky="sw")
        
        self.input_textbox = ctk.CTkTextbox(self, height=120)
        self.input_textbox.grid(row=3, column=0, padx=20, pady=(0, 5), sticky="ew")
        
        self.btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.btn_frame.grid(row=4, column=0, padx=20, pady=10)
        
        self.encrypt_btn = ctk.CTkButton(self.btn_frame, text="Encrypt", command=self.encrypt_text)
        self.encrypt_btn.pack(side="left", padx=10)
        
        self.decrypt_btn = ctk.CTkButton(self.btn_frame, text="Decrypt", command=self.decrypt_text)
        self.decrypt_btn.pack(side="left", padx=10)
        
        self.result_label = ctk.CTkLabel(self, text="Output Result:")
        self.result_label.grid(row=5, column=0, padx=20, pady=(10,0), sticky="w")
        
        self.output_textbox = ctk.CTkTextbox(self, height=120)
        self.output_textbox.grid(row=6, column=0, padx=20, pady=5, sticky="ew")
        
        self.copy_btn = ctk.CTkButton(self, text="Copy to Clipboard", command=self.copy_output)
        self.copy_btn.grid(row=7, column=0, padx=20, pady=10, sticky="w")

        self.status_label = ctk.CTkLabel(self, text="")
        self.status_label.grid(row=8, column=0, padx=20, pady=5, sticky="w")

    def _get_fernet(self, password: str, salt: bytes):
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=390000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        return Fernet(key)

    def encrypt_text(self):
        password = self.key_entry.get()
        text = self.input_textbox.get("1.0", "end-1c")
        
        if not password or not text:
            self.status_label.configure(text="Error: Password and Text must not be empty", text_color="red")
            return
            
        try:
            salt = os.urandom(16)
            f = self._get_fernet(password, salt)
            encrypted = f.encrypt(text.encode())
            # Output salt + encrypted data (encoded as base64 so it can be typed/copied easily)
            final_data = base64.b64encode(salt + encrypted).decode('utf-8')
            
            self.output_textbox.delete("1.0", "end")
            self.output_textbox.insert("1.0", final_data)
            self.status_label.configure(text="Encryption successful!", text_color="green")
        except Exception as e:
            self.status_label.configure(text=f"Error: {e}", text_color="red")

    def decrypt_text(self):
        password = self.key_entry.get()
        encrypted_text = self.input_textbox.get("1.0", "end-1c").strip()
        
        if not password or not encrypted_text:
            self.status_label.configure(text="Error: Password and Encrypted Text must not be empty", text_color="red")
            return
            
        try:
            raw_data = base64.b64decode(encrypted_text)
            salt = raw_data[:16]
            encrypted = raw_data[16:]
            
            f = self._get_fernet(password, salt)
            decrypted = f.decrypt(encrypted).decode('utf-8')
            
            self.output_textbox.delete("1.0", "end")
            self.output_textbox.insert("1.0", decrypted)
            self.status_label.configure(text="Decryption successful!", text_color="green")
        except Exception as e:
            self.status_label.configure(text="Error: Decryption failed (wrong password or data)", text_color="red")

    def copy_output(self):
        content = self.output_textbox.get("1.0", "end-1c")
        if content:
            self.master.clipboard_clear()
            self.master.clipboard_append(content)
            self.status_label.configure(text="Copied to clipboard!", text_color="green")
