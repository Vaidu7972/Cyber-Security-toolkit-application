import customtkinter as ctk
import re

class PasswordCheckerModule(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, corner_radius=0, fg_color="transparent")
        
        self.grid_columnconfigure(0, weight=1)
        
        self.title_label = ctk.CTkLabel(self, text="Password Strength Checker", font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.grid(row=0, column=0, padx=20, pady=20, sticky="nw")
        
        self.password_entry = ctk.CTkEntry(self, show="*", placeholder_text="Enter password to check")
        self.password_entry.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        self.password_entry.bind("<KeyRelease>", self.check_password)
        
        self.result_label = ctk.CTkLabel(self, text="Strength: N/A", font=ctk.CTkFont(size=18, weight="bold"))
        self.result_label.grid(row=2, column=0, padx=20, pady=10, sticky="w")
        
        self.details_textbox = ctk.CTkTextbox(self, height=200)
        self.details_textbox.grid(row=3, column=0, padx=20, pady=10, sticky="ew")

    def check_password(self, event=None):
        pwd = self.password_entry.get()
        if not pwd:
            self.result_label.configure(text="Strength: N/A", text_color="gray")
            self.details_textbox.delete("1.0", "end")
            return
            
        score = 0
        details = []
        
        # Length check
        if len(pwd) >= 8:
            score += 1
            details.append("[✓] Length >= 8")
        else:
            details.append("[✗] Length < 8 (Try making it longer)")
            
        if len(pwd) >= 12:
            score += 1
            details.append("[✓] Length >= 12")
            
        # Uppercase
        if re.search(r'[A-Z]', pwd):
            score += 1
            details.append("[✓] Contains uppercase letter")
        else:
            details.append("[✗] Missing uppercase letter")
            
        # Lowercase
        if re.search(r'[a-z]', pwd):
            score += 1
            details.append("[✓] Contains lowercase letter")
        else:
            details.append("[✗] Missing lowercase letter")
            
        # Digits
        if re.search(r'\d', pwd):
            score += 1
            details.append("[✓] Contains number")
        else:
            details.append("[✗] Missing number")
            
        # Special characters
        if re.search(r'[!@#$%^&*(),.?":{}|<>]', pwd):
            score += 1
            details.append("[✓] Contains special character")
        else:
            details.append("[✗] Missing special character")
            
        # Evaluate
        if score < 3:
            self.result_label.configure(text="Strength: Weak", text_color="#c0392b") # Red
        elif score < 5:
            self.result_label.configure(text="Strength: Medium", text_color="#d35400") # Orange
        else:
            self.result_label.configure(text="Strength: Strong", text_color="#27ae60") # Green
            
        self.details_textbox.delete("1.0", "end")
        self.details_textbox.insert("1.0", "\n".join(details))
