import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import shutil
from PIL import Image, ImageTk, ImageGrab
import io

# Try importing win32clipboard for copying TO clipboard functionality
try:
    import win32clipboard
    CLIPBOARD_AVAILABLE = True
except ImportError:
    CLIPBOARD_AVAILABLE = False

# --- CONFIGURATION ---
SAVE_DIR = "data/images"

properties_data = {
  "PG004": {
    "title": "Comfortable PG for Boys - Sector 17",
    "location": { "sector": "Sector 17", "city": "Chandigarh" }
  },
  "PG005": {
    "title": "Exclusive PG for Girls - Sector 9",
    "location": { "sector": "Sector 9", "city": "Chandigarh" }
  },
  "FL002": {
    "title": "Spacious 2 BHK Apartment",
    "location": { "sector": "Sector 35", "city": "Chandigarh" }
  },
  "PG006": {
    "title": "Affordable PG for Boys - Sector 11",
    "location": { "sector": "Sector 11", "city": "Chandigarh" }
  },
  "PG007": {
    "title": "Shared PG in 10 BHK Independent Villa - Mohali",
    "location": { "sector": "Mohali", "city": "Chandigarh" }
  },
  "FL003": {
    "title": "Modern 1 BHK Flat in Mohali",
    "location": { "sector": "Phase 3B2", "city": "Mohali" }
  },
  "PG008": {
    "title": "Budget PG for Boys - Sector 8",
    "location": { "sector": "Sector 8", "city": "Chandigarh" }
  },
  "PG009": {
    "title": "Premium PG for Girls in Mohali",
    "location": { "sector": "Phase 7", "city": "Mohali" }
  },
  "FL004": {
    "title": "Cozy 3 BHK Villa",
    "location": { "sector": "Sector 44", "city": "Chandigarh" }
  },
  "PG010": {
    "title": "Standard PG for Boys - Sector 19",
    "location": { "sector": "Sector 19", "city": "Chandigarh" }
  },
  "PG011": {
    "title": "Elegant PG for Girls - Sector 23",
    "location": { "sector": "Sector 23", "city": "Chandigarh" }
  },
  "FL005": {
    "title": "Budget 1 BHK in Mohali",
    "location": { "sector": "Phase 5", "city": "Mohali" }
  },
  "PG012": {
    "title": "Value PG for Boys - Sector 7",
    "location": { "sector": "Sector 7", "city": "Chandigarh" }
  },
  "PG013": {
    "title": "High-End PG for Girls in Mohali",
    "location": { "sector": "Phase 10", "city": "Mohali" }
  },
  "FL006": {
    "title": "Luxurious 2 BHK Penthouse",
    "location": { "sector": "Sector 38", "city": "Chandigarh" }
  }
}

class PlotImageManager:
    def __init__(self, root):
        self.root = root
        self.root.title("Real Estate Image Manager (WebP Support)")
        self.root.geometry("800x500")
        
        # Ensure output directory exists
        if not os.path.exists(SAVE_DIR):
            os.makedirs(SAVE_DIR)

        # Bind Paste Event (Ctrl+V)
        self.root.bind('<Control-v>', self.paste_image_from_clipboard)

        # --- GUI LAYOUT ---
        
        # Left Frame: List of IDs
        left_frame = tk.Frame(root, width=200, bg="#f0f0f0")
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
        
        tk.Label(left_frame, text="Select Plot ID", font=("Arial", 10, "bold")).pack(pady=5)
        
        scrollbar = tk.Scrollbar(left_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.listbox = tk.Listbox(left_frame, yscrollcommand=scrollbar.set, font=("Consolas", 10))
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.listbox.yview)
        
        self.listbox.bind('<<ListboxSelect>>', self.on_select)

        # Right Frame: Details, Preview, and Buttons
        right_frame = tk.Frame(root, width=550)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Details
        self.lbl_id = tk.Label(right_frame, text="ID: None", font=("Arial", 14, "bold"), anchor="w")
        self.lbl_id.pack(fill=tk.X)
        
        self.lbl_title = tk.Label(right_frame, text="Title: -", anchor="w")
        self.lbl_title.pack(fill=tk.X)
        
        self.lbl_loc = tk.Label(right_frame, text="Location: -", anchor="w")
        self.lbl_loc.pack(fill=tk.X)

        self.lbl_status = tk.Label(right_frame, text="Status: Select an ID", fg="gray", anchor="w")
        self.lbl_status.pack(fill=tk.X, pady=5)

        # Image Preview Area
        self.preview_frame = tk.Frame(right_frame, width=400, height=250, bg="#dddddd")
        self.preview_frame.pack(pady=10)
        self.preview_frame.pack_propagate(False) # Don't shrink

        self.lbl_image_preview = tk.Label(self.preview_frame, text="No Image\n(Ctrl+V to Paste)", bg="#dddddd")
        self.lbl_image_preview.pack(fill=tk.BOTH, expand=True)

        # Buttons
        btn_frame = tk.Frame(right_frame)
        btn_frame.pack(pady=10)

        self.btn_upload = tk.Button(btn_frame, text="Upload File", command=self.upload_from_file, state=tk.DISABLED, bg="#2196F3", fg="white", padx=10)
        self.btn_upload.pack(side=tk.LEFT, padx=5)

        self.btn_paste = tk.Button(btn_frame, text="Paste from Clipboard (Ctrl+V)", command=self.paste_image_from_clipboard, state=tk.DISABLED, bg="#4CAF50", fg="white", padx=10)
        self.btn_paste.pack(side=tk.LEFT, padx=5)

        # Populate List
        self.load_data()

    def load_data(self):
        for plot_id in properties_data.keys():
            self.listbox.insert(tk.END, plot_id)

    def on_select(self, event):
        selection = self.listbox.curselection()
        if selection:
            index = selection[0]
            plot_id = self.listbox.get(index)
            data = properties_data[plot_id]
            self.selected_id = plot_id
            
            # Update Info
            self.lbl_id.config(text=f"ID: {plot_id}")
            self.lbl_title.config(text=f"Title: {data['title']}")
            self.lbl_loc.config(text=f"Location: {data['location']['sector']}, {data['location']['city']}")
            
            # Enable buttons
            self.btn_upload.config(state=tk.NORMAL)
            self.btn_paste.config(state=tk.NORMAL)

            # Check for existing WebP image
            expected_path = os.path.join(SAVE_DIR, f"{plot_id}.webp")
            
            if os.path.exists(expected_path):
                self.lbl_status.config(text="✓ Image exists (WebP)", fg="green")
                self.show_preview(expected_path)
            else:
                self.lbl_status.config(text="⚠ No image found. Paste (Ctrl+V) or Upload.", fg="red")
                self.lbl_image_preview.config(image='', text="No Image\n\nCopy image from Google\nand press Ctrl+V here")

            # Copy text details to clipboard automatically
            copy_text = f"{data['title']} - {data['location']['sector']}, {data['location']['city']}"
            self.root.clipboard_clear()
            self.root.clipboard_append(copy_text)

    def show_preview(self, image_path=None, pil_image=None):
        """Displays image in the GUI label"""
        try:
            if image_path:
                img = Image.open(image_path)
            elif pil_image:
                img = pil_image
            else:
                return

            # Resize for preview (maintaining aspect ratio)
            img.thumbnail((380, 240))
            
            # Convert to Tkinter PhotoImage
            self.tk_image = ImageTk.PhotoImage(img)
            self.lbl_image_preview.config(image=self.tk_image, text="")
        except Exception as e:
            print(f"Preview Error: {e}")
            self.lbl_image_preview.config(image='', text="Error loading preview")

    def save_image_as_webp(self, img_obj):
        """Saves PIL Image object as WebP"""
        try:
            filename = f"{self.selected_id}.webp"
            save_path = os.path.join(SAVE_DIR, filename)

            # Convert to RGB if necessary (WebP handles transparency, but just in case)
            if img_obj.mode == 'P':
                img_obj = img_obj.convert('RGBA')
            
            # Save as WebP
            img_obj.save(save_path, "WEBP", quality=85)
            
            self.lbl_status.config(text=f"✓ Saved as {filename}", fg="green")
            self.show_preview(save_path) # Reload from disk to confirm
            return True
        except Exception as e:
            messagebox.showerror("Save Error", str(e))
            return False

    def paste_image_from_clipboard(self, event=None):
        if not hasattr(self, 'selected_id'):
            messagebox.showwarning("Warning", "Please select a Plot ID first.")
            return

        # Grab content from clipboard
        img = ImageGrab.grabclipboard()

        if isinstance(img, Image.Image):
            # It's actual image data (e.g. from Browser Copy Image)
            print("Image data detected.")
            if self.save_image_as_webp(img):
                print(f"Pasted image saved for {self.selected_id}")
        
        elif isinstance(img, list):
            # It's a file path (e.g. Copied file from Desktop)
            if len(img) > 0 and os.path.isfile(img[0]):
                try:
                    file_img = Image.open(img[0])
                    self.save_image_as_webp(file_img)
                except Exception as e:
                    messagebox.showerror("Error", "Clipboard file is not a valid image.")
        else:
            self.lbl_status.config(text="⚠ No image in clipboard", fg="orange")
            # Don't show popup for Ctrl+V miss, just update status
    
    def upload_from_file(self):
        file_path = filedialog.askopenfilename(
            title="Select Image",
            filetypes=[("Image Files", "*.jpg *.jpeg *.png *.webp *.bmp")]
        )
        if file_path:
            try:
                img = Image.open(file_path)
                self.save_image_as_webp(img)
            except Exception as e:
                messagebox.showerror("Error", f"Could not load image: {e}")

# --- MAIN RUN ---
if __name__ == "__main__":
    root = tk.Tk()
    app = PlotImageManager(root)
    root.mainloop()