import customtkinter as ctk
import sqlite3
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import os

class SecureNotesModule(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, corner_radius=0, fg_color="transparent")
        
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=1)
        
        self.db_path = "notes.db"
        self._init_db()
        self.master_key = None
        self.fernet = None
        
        # Header
        self.title_label = ctk.CTkLabel(self, text="Secure Encrypted Notes", font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.grid(row=0, column=0, columnspan=2, padx=20, pady=(20, 10), sticky="nw")
        
        # Authentication Frame
        self.auth_frame = ctk.CTkFrame(self)
        self.auth_frame.grid(row=1, column=0, columnspan=2, padx=20, pady=10, sticky="ew")
        
        ctk.CTkLabel(self.auth_frame, text="Master Password:").pack(side="left", padx=10, pady=10)
        self.password_entry = ctk.CTkEntry(self.auth_frame, show="*")
        self.password_entry.pack(side="left", padx=10, pady=10)
        self.unlock_btn = ctk.CTkButton(self.auth_frame, text="Unlock / Initialize", command=self.unlock_notes)
        self.unlock_btn.pack(side="left", padx=10, pady=10)
        
        self.status_label = ctk.CTkLabel(self.auth_frame, text="Locked", text_color="#d35400")
        self.status_label.pack(side="left", padx=10)

        # Content Frame (hidden until unlocked)
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(1, weight=3)
        self.content_frame.grid_rowconfigure(0, weight=1)
        
        # Left sidebar for note list
        self.note_list_frame = ctk.CTkFrame(self.content_frame)
        self.note_list_frame.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        
        self.new_note_btn = ctk.CTkButton(self.note_list_frame, text="+ New Note", command=self.clear_editor)
        self.new_note_btn.pack(pady=10, padx=10, fill="x")
        
        self.notes_listbox = ctk.CTkScrollableFrame(self.note_list_frame)
        self.notes_listbox.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Right area for editing
        self.editor_frame = ctk.CTkFrame(self.content_frame)
        self.editor_frame.grid(row=0, column=1, sticky="nsew")
        
        ctk.CTkLabel(self.editor_frame, text="Title:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.note_title = ctk.CTkEntry(self.editor_frame)
        self.note_title.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        self.editor_frame.grid_columnconfigure(1, weight=1)
        
        self.note_content = ctk.CTkTextbox(self.editor_frame)
        self.note_content.grid(row=1, column=0, columnspan=2, padx=10, pady=10, sticky="nsew")
        self.editor_frame.grid_rowconfigure(1, weight=1)
        
        self.action_frame = ctk.CTkFrame(self.editor_frame, fg_color="transparent")
        self.action_frame.grid(row=2, column=0, columnspan=2, pady=10)
        
        self.save_btn = ctk.CTkButton(self.action_frame, text="Save Note", command=self.save_note)
        self.save_btn.pack(side="left", padx=10)
        
        self.delete_btn = ctk.CTkButton(self.action_frame, text="Delete Note", command=self.delete_note, fg_color="#c0392b", hover_color="#922b21")
        self.delete_btn.pack(side="left", padx=10)
        
        self.current_note_id = None
        self.notional_buttons = []

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                content TEXT
            )
        ''')
        conn.commit()
        conn.close()

    def unlock_notes(self):
        pwd = self.password_entry.get()
        if not pwd:
            self.status_label.configure(text="Enter password", text_color="#c0392b")
            return
            
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b"cyber_toolkit_salt_fixed_for_local_db", # Fixed salt for simplicity
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(pwd.encode()))
        self.fernet = Fernet(key)
        
        self.status_label.configure(text="Unlocked", text_color="#27ae60")
        self.password_entry.configure(state="disabled")
        self.unlock_btn.configure(state="disabled")
        
        self.content_frame.grid(row=2, column=0, columnspan=2, padx=20, pady=10, sticky="nsew")
        self.load_notes_list()

    def load_notes_list(self):
        for btn in self.notional_buttons:
            btn.destroy()
        self.notional_buttons.clear()
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT id, title FROM notes")
            rows = cursor.fetchall()
            
            for row in rows:
                note_id = row[0]
                encrypted_title = row[1]
                try:
                    title = self.fernet.decrypt(encrypted_title.encode()).decode()
                except:
                    title = "[Decryption Failed]"
                    
                btn = ctk.CTkButton(self.notes_listbox, text=title, command=lambda nid=note_id: self.open_note(nid), anchor="w")
                btn.pack(fill="x", pady=2)
                self.notional_buttons.append(btn)
                
            conn.close()
        except Exception as e:
            print("Error loading notes:", e)

    def clear_editor(self):
        self.current_note_id = None
        self.note_title.delete(0, "end")
        self.note_content.delete("1.0", "end")

    def open_note(self, note_id):
        self.current_note_id = note_id
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT title, content FROM notes WHERE id=?", (note_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            try:
                title = self.fernet.decrypt(row[0].encode()).decode()
                content = self.fernet.decrypt(row[1].encode()).decode()
                
                self.note_title.delete(0, "end")
                self.note_title.insert(0, title)
                self.note_content.delete("1.0", "end")
                self.note_content.insert("1.0", content)
            except Exception as e:
                self.note_title.delete(0, "end")
                self.note_title.insert(0, "Error decrypting note")
                self.note_content.delete("1.0", "end")
                self.note_content.insert("1.0", "Wrong master password or corrupted data.")

    def save_note(self):
        title = self.note_title.get()
        content = self.note_content.get("1.0", "end-1c")
        
        if not title:
            return
            
        enc_title = self.fernet.encrypt(title.encode()).decode()
        enc_content = self.fernet.encrypt(content.encode()).decode()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if self.current_note_id is None:
            cursor.execute("INSERT INTO notes (title, content) VALUES (?, ?)", (enc_title, enc_content))
            self.current_note_id = cursor.lastrowid
        else:
            cursor.execute("UPDATE notes SET title=?, content=? WHERE id=?", (enc_title, enc_content, self.current_note_id))
            
        conn.commit()
        conn.close()
        self.load_notes_list()

    def delete_note(self):
        if self.current_note_id is not None:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM notes WHERE id=?", (self.current_note_id,))
            conn.commit()
            conn.close()
            self.clear_editor()
            self.load_notes_list()
