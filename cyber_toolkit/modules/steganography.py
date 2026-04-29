import customtkinter as ctk
from PIL import Image
from tkinter import filedialog
import os

class SteganographyModule(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, corner_radius=0, fg_color="transparent")
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        self.title_label = ctk.CTkLabel(self, text="Steganography Tool", font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.grid(row=0, column=0, columnspan=2, padx=20, pady=(20, 10), sticky="nw")
        
        self.image_path = None
        
        # Left Panel (Image)
        self.left_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.left_frame.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        
        self.upload_btn = ctk.CTkButton(self.left_frame, text="Upload Image (PNG)", command=self.upload_image)
        self.upload_btn.pack(pady=10)
        
        self.image_label = ctk.CTkLabel(self.left_frame, text="No image selected\n(Upload a PNG or BMP)", width=250, height=250, fg_color="gray20", corner_radius=8)
        self.image_label.pack(pady=10)
        self.img_info = ctk.CTkLabel(self.left_frame, text="")
        self.img_info.pack()

        # Right Panel (Text and Actions)
        self.right_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.right_frame.grid(row=1, column=1, padx=20, pady=10, sticky="nsew")
        
        ctk.CTkLabel(self.right_frame, text="Message to Encode OR Decoded Message:").pack(anchor="w", pady=5)
        self.text_area = ctk.CTkTextbox(self.right_frame, height=150)
        self.text_area.pack(fill="both", expand=True, pady=5)
        
        self.action_frame = ctk.CTkFrame(self.right_frame, fg_color="transparent")
        self.action_frame.pack(fill="x", pady=10)
        
        self.encode_btn = ctk.CTkButton(self.action_frame, text="Encode Message & Save", command=self.encode_message)
        self.encode_btn.pack(side="left", padx=5, expand=True, fill="x")
        
        self.decode_btn = ctk.CTkButton(self.action_frame, text="Decode Message", command=self.decode_message)
        self.decode_btn.pack(side="left", padx=5, expand=True, fill="x")
        
        self.status_label = ctk.CTkLabel(self, text="")
        self.status_label.grid(row=2, column=0, columnspan=2, padx=20, pady=10, sticky="w")
        
    def upload_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.png *.bmp")])
        if file_path:
            self.image_path = file_path
            img = Image.open(file_path)
            img.thumbnail((250, 250))
            ctk_image = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
            self.image_label.configure(image=ctk_image, text="")
            self.img_info.configure(text=os.path.basename(file_path))
            self.status_label.configure(text="Image loaded.", text_color="white")

    def _encode_data(self, image, data):
        # Data format: data + delimiter
        data += "#####" # Delimiter to know when to stop
        data_bin = ''.join([format(ord(i), "08b") for i in data])
        data_len = len(data_bin)
        
        encoded_img = image.copy()
        width, height = image.size
        
        data_idx = 0
        for y in range(height):
            for x in range(width):
                pixel = list(encoded_img.getpixel((x, y)))
                for i in range(3): # modify R, G, B channels
                    if data_idx < data_len:
                        pixel[i] = pixel[i] & ~1 | int(data_bin[data_idx])
                        data_idx += 1
                encoded_img.putpixel((x, y), tuple(pixel))
                if data_idx >= data_len:
                    return encoded_img
        return encoded_img

    def encode_message(self):
        if not self.image_path:
            self.status_label.configure(text="Error: Upload an image first.", text_color="red")
            return
            
        message = self.text_area.get("1.0", "end-1c")
        if not message:
            self.status_label.configure(text="Error: Message cannot be empty.", text_color="red")
            return
            
        try:
            img = Image.open(self.image_path)
            if img.mode != 'RGB':
                img = img.convert('RGB')
                
            encoded_img = self._encode_data(img, message)
            
            save_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG files", "*.png")])
            if save_path:
                encoded_img.save(save_path)
                self.status_label.configure(text="Image encoded and saved successfully!", text_color="green")
        except Exception as e:
            self.status_label.configure(text=f"Error: {str(e)}", text_color="red")

    def _decode_data(self, image):
        binary_data = ""
        width, height = image.size
        for y in range(height):
            for x in range(width):
                pixel = list(image.getpixel((x, y)))
                for i in range(3):
                    binary_data += str(pixel[i] & 1)
        
        # split by 8 bits
        all_bytes = [binary_data[i: i+8] for i in range(0, len(binary_data), 8)]
        decoded_data = ""
        for b in all_bytes:
            decoded_data += chr(int(b, 2))
            if decoded_data[-5:] == "#####":
                break
        return decoded_data[:-5]

    def decode_message(self):
        if not self.image_path:
            self.status_label.configure(text="Error: Upload an image first.", text_color="red")
            return
            
        try:
            img = Image.open(self.image_path)
            if img.mode != 'RGB':
                img = img.convert('RGB')
                
            hidden_text = self._decode_data(img)
            self.text_area.delete("1.0", "end")
            self.text_area.insert("1.0", hidden_text)
            self.status_label.configure(text="Message decoded successfully!", text_color="green")
        except Exception as e:
            self.status_label.configure(text="Error decoding message. Ensure this image has a hidden message.", text_color="red")
