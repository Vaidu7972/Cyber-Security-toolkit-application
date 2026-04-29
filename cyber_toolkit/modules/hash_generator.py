import customtkinter as ctk
import hashlib
from tkinter import filedialog
import os

class HashGeneratorModule(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, corner_radius=0, fg_color="transparent")
        
        self.grid_columnconfigure(0, weight=1)
        
        self.title_label = ctk.CTkLabel(self, text="Hash Generator", font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="nw")
        
        self.tabview = ctk.CTkTabview(self)
        self.tabview.grid(row=1, column=0, padx=20, pady=(0, 10), sticky="ew")
        self.tabview.add("Text")
        self.tabview.add("File")
        
        # Text Tab
        self.text_entry = ctk.CTkTextbox(self.tabview.tab("Text"), height=100)
        self.text_entry.pack(padx=10, pady=10, fill="x")
        
        # File Tab
        self.file_path_label = ctk.CTkLabel(self.tabview.tab("File"), text="No file selected")
        self.file_path_label.pack(padx=10, pady=(10, 5))
        self.select_file_btn = ctk.CTkButton(self.tabview.tab("File"), text="Select File", command=self.select_file)
        self.select_file_btn.pack(padx=10, pady=5)
        self.selected_file_path = None
        
        # Output frame
        self.output_frame = ctk.CTkFrame(self)
        self.output_frame.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        self.output_frame.grid_columnconfigure(1, weight=1)
        
        self.hash_btn_frame = ctk.CTkFrame(self.output_frame, fg_color="transparent")
        self.hash_btn_frame.grid(row=0, column=0, columnspan=2, pady=10)
        
        ctk.CTkButton(self.hash_btn_frame, text="Generate MD5", command=lambda: self.generate_hash('md5')).pack(side="left", padx=5)
        ctk.CTkButton(self.hash_btn_frame, text="Generate SHA-1", command=lambda: self.generate_hash('sha1')).pack(side="left", padx=5)
        ctk.CTkButton(self.hash_btn_frame, text="Generate SHA-256", command=lambda: self.generate_hash('sha256')).pack(side="left", padx=5)
        
        self.result_var = ctk.StringVar()
        self.result_entry = ctk.CTkEntry(self.output_frame, textvariable=self.result_var, state="readonly")
        self.result_entry.grid(row=1, column=0, columnspan=2, padx=10, pady=10, sticky="ew")
        
        # Compare
        self.compare_label = ctk.CTkLabel(self.output_frame, text="Compare with Hash:")
        self.compare_label.grid(row=2, column=0, padx=10, pady=5, sticky="w")
        
        self.compare_entry = ctk.CTkEntry(self.output_frame)
        self.compare_entry.grid(row=2, column=1, padx=10, pady=5, sticky="ew")
        
        self.compare_btn = ctk.CTkButton(self.output_frame, text="Compare", command=self.compare_hashes)
        self.compare_btn.grid(row=3, column=0, columnspan=2, padx=10, pady=10)
        
        self.compare_result = ctk.CTkLabel(self.output_frame, text="")
        self.compare_result.grid(row=4, column=0, columnspan=2, pady=5)

    def select_file(self):
        file_path = filedialog.askopenfilename()
        if file_path:
            self.selected_file_path = file_path
            self.file_path_label.configure(text=os.path.basename(file_path))

    def generate_hash(self, algo):
        try:
            h = hashlib.new(algo)
            current_tab = self.tabview.get()
            
            if current_tab == "Text":
                text = self.text_entry.get("1.0", "end-1c")
                if not text:
                    self.result_var.set("Error: Text is empty")
                    return
                h.update(text.encode('utf-8'))
            else:
                if not self.selected_file_path:
                    self.result_var.set("Error: No file selected")
                    return
                with open(self.selected_file_path, "rb") as f:
                    for chunk in iter(lambda: f.read(4096), b""):
                        h.update(chunk)
            
            self.result_var.set(h.hexdigest())
            self.compare_result.configure(text="")
        except Exception as e:
            self.result_var.set(f"Error: {str(e)}")

    def compare_hashes(self):
        gen_hash = self.result_var.get().strip().lower()
        comp_hash = self.compare_entry.get().strip().lower()
        
        if not gen_hash or "error" in gen_hash:
            self.compare_result.configure(text="Please generate a valid hash first", text_color="orange")
            return
            
        if not comp_hash:
            self.compare_result.configure(text="Please enter a hash to compare", text_color="orange")
            return
            
        if gen_hash == comp_hash:
            self.compare_result.configure(text="Hashes Match! [✓]", text_color="#27ae60")
        else:
            self.compare_result.configure(text="Hashes Do Not Match! [✗]", text_color="#c0392b")
