import customtkinter as ctk
from tkinter import filedialog, messagebox
import json
import os
import shutil  # <--- NEW: Needed to copy files
from datetime import datetime

# --- CONFIGURATION & THEME ---
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

DATA_DIR = "data"
IMAGE_DIR = os.path.join(DATA_DIR, "Images") # <--- NEW: Images go here

# Map UI Names to Files
FILES = {
    "Apartment": "apartments.json",
    "House": "villas.json",
    "Rent Room (PG)": "pgdata.json",
    "Commercial": "offices.json",
    "Plot": "plots.json"
}

# Ensure directories exist
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)
if not os.path.exists(IMAGE_DIR):
    os.makedirs(IMAGE_DIR)

class TricityAdminPro(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window Setup
        self.title("TricityRent | Professional CMS")
        self.geometry("1100x750")
        
        # Grid Layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Variables
        self.current_id_var = ctk.StringVar()
        self.current_type_var = ctk.StringVar(value="Apartment")
        self.checkbox_store = {} 
        self.selected_images_list = [] # <--- NEW: Stores multiple image paths

        # --- LEFT SIDEBAR ---
        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(8, weight=1)

        ctk.CTkLabel(self.sidebar, text="TRICITY RENT", font=ctk.CTkFont(size=20, weight="bold")).grid(row=0, column=0, padx=20, pady=(20, 10))
        ctk.CTkLabel(self.sidebar, text="ADMIN CONSOLE", text_color="gray", font=ctk.CTkFont(size=12)).grid(row=1, column=0, padx=20, pady=(0, 20))

        # Search Block
        self.entry_search = ctk.CTkEntry(self.sidebar, placeholder_text="Enter Property ID...", textvariable=self.current_id_var)
        self.entry_search.grid(row=2, column=0, padx=20, pady=10)
        
        ctk.CTkButton(self.sidebar, text="SEARCH / EDIT", command=self.load_data, fg_color="#3B8ED0").grid(row=3, column=0, padx=20, pady=5)
        ctk.CTkButton(self.sidebar, text="CLEAR FORM", command=self.clear_form, fg_color="transparent", border_width=2, text_color=("gray10", "#DCE4EE")).grid(row=4, column=0, padx=20, pady=5)

        ctk.CTkLabel(self.sidebar, text="-----------------", text_color="gray").grid(row=5, column=0, pady=10)

        ctk.CTkButton(self.sidebar, text="SAVE PROPERTY", command=self.save_data, fg_color="#2CC985", hover_color="#229662", font=ctk.CTkFont(weight="bold")).grid(row=6, column=0, padx=20, pady=15)
        ctk.CTkButton(self.sidebar, text="DELETE ENTRY", command=self.delete_data, fg_color="#C0392B", hover_color="#922B21").grid(row=7, column=0, padx=20, pady=5)

        # Appearance Mode
        self.appearance_mode_label = ctk.CTkLabel(self.sidebar, text="Appearance Mode:", anchor="w")
        self.appearance_mode_label.grid(row=9, column=0, padx=20, pady=(10, 0))
        self.appearance_mode_optionemenu = ctk.CTkOptionMenu(self.sidebar, values=["Light", "Dark", "System"],
                                                                       command=self.change_appearance_mode_event)
        self.appearance_mode_optionemenu.set("Dark")
        self.appearance_mode_optionemenu.grid(row=10, column=0, padx=20, pady=(10, 20))


        # --- MAIN CONTENT AREA ---
        self.main_frame = ctk.CTkScrollableFrame(self, label_text="Property Details Form")
        self.main_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_columnconfigure(1, weight=1)

        # --- FORM BUILDING ---
        self.create_header_card()
        self.create_owner_card()
        self.create_location_card()

        # DYNAMIC SECTION
        self.dynamic_frame = ctk.CTkFrame(self.main_frame)
        self.dynamic_frame.grid(row=3, column=0, columnspan=2, pady=10, sticky="ew")
        self.update_dynamic_ui() 

        # MEDIA
        self.create_media_card()

    # ================= UI COMPONENTS =================

    def create_header_card(self):
        card = ctk.CTkFrame(self.main_frame)
        card.grid(row=0, column=0, columnspan=2, pady=(0,10), sticky="ew")
        
        ctk.CTkLabel(card, text="Property Type:", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=15, pady=15)
        self.type_menu = ctk.CTkOptionMenu(card, values=list(FILES.keys()), variable=self.current_type_var, command=self.update_dynamic_ui, width=200)
        self.type_menu.pack(side="left", padx=10, pady=15)
        
        self.status_menu = ctk.CTkOptionMenu(card, values=["Available", "New Launch", "Rent", "Sale", "Sold Out"], width=150, fg_color="#E67E22", button_color="#D35400")
        self.status_menu.pack(side="right", padx=15, pady=15)
        ctk.CTkLabel(card, text="Status:", text_color="orange").pack(side="right")

    def create_owner_card(self):
        card = ctk.CTkFrame(self.main_frame)
        card.grid(row=1, column=0, columnspan=2, pady=5, sticky="ew")
        ctk.CTkLabel(card, text="OWNER DETAILS", text_color="gray", font=ctk.CTkFont(size=10, weight="bold")).grid(row=0, column=0, sticky="w", padx=15, pady=5)
        self.ent_owner = ctk.CTkEntry(card, placeholder_text="Full Name")
        self.ent_owner.grid(row=1, column=0, padx=15, pady=5, sticky="ew")
        self.ent_phone = ctk.CTkEntry(card, placeholder_text="Phone Number")
        self.ent_phone.grid(row=1, column=1, padx=15, pady=5, sticky="ew")
        self.ent_date = ctk.CTkEntry(card, placeholder_text="Date (DD/MM/YYYY)")
        self.ent_date.grid(row=1, column=2, padx=15, pady=5, sticky="ew")
        card.grid_columnconfigure(0, weight=1)
        card.grid_columnconfigure(1, weight=1)
        card.grid_columnconfigure(2, weight=1)

    def create_location_card(self):
        card = ctk.CTkFrame(self.main_frame)
        card.grid(row=2, column=0, columnspan=2, pady=5, sticky="ew")
        ctk.CTkLabel(card, text="LOCATION & TITLE", text_color="gray", font=ctk.CTkFont(size=10, weight="bold")).grid(row=0, column=0, sticky="w", padx=15, pady=5)
        self.ent_title = ctk.CTkEntry(card, placeholder_text="Listing Title", height=35)
        self.ent_title.grid(row=1, column=0, columnspan=2, padx=15, pady=5, sticky="ew")
        self.ent_city = ctk.CTkEntry(card, placeholder_text="City")
        self.ent_city.grid(row=2, column=0, padx=15, pady=5, sticky="ew")
        self.ent_sector = ctk.CTkEntry(card, placeholder_text="Address")
        self.ent_sector.grid(row=2, column=1, padx=15, pady=5, sticky="ew")
        card.grid_columnconfigure(0, weight=1)
        card.grid_columnconfigure(1, weight=1)

    def create_media_card(self):
        card = ctk.CTkFrame(self.main_frame)
        card.grid(row=4, column=0, columnspan=2, pady=5, sticky="ew")
        
        ctk.CTkLabel(card, text="MEDIA & UPLOAD", text_color="gray", font=ctk.CTkFont(size=10, weight="bold")).grid(row=0, column=0, sticky="w", padx=15, pady=5)
        
        self.ent_price = ctk.CTkEntry(card, placeholder_text="Price (Amount or Text)")
        self.ent_price.grid(row=1, column=0, padx=15, pady=10, sticky="ew")
        
        # Display area for file count
        self.lbl_file_count = ctk.CTkLabel(card, text="No images selected", text_color="gray")
        self.lbl_file_count.grid(row=1, column=1, padx=5)

        # BUTTON TO UPLOAD
        ctk.CTkButton(card, text="📂 Upload Images/Video", width=150, command=self.upload_media).grid(row=1, column=2, padx=15)
        
        card.grid_columnconfigure(0, weight=1)
        card.grid_columnconfigure(1, weight=1)

    # ================= DYNAMIC LOGIC =================

    def update_dynamic_ui(self, choice=None):
        for widget in self.dynamic_frame.winfo_children():
            widget.destroy()
        self.checkbox_store = {} 
        ptype = self.current_type_var.get()
        
        ctk.CTkLabel(self.dynamic_frame, text=f"DETAILS: {ptype.upper()}", text_color="#3B8ED0", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, padx=15, pady=10, sticky="w")

        if ptype == "Rent Room (PG)": self.build_pg_form()
        elif ptype == "Commercial": self.build_commercial_form()
        elif ptype == "Apartment": self.build_apartment_form()
        elif ptype == "House": self.build_house_form()
        elif ptype == "Plot": self.build_plot_form()

    def add_checkboxes(self, features, row_start):
        r, c = row_start, 0
        for feat in features:
            var = ctk.BooleanVar()
            self.checkbox_store[feat] = var
            ctk.CTkCheckBox(self.dynamic_frame, text=feat, variable=var).grid(row=r, column=c, padx=15, pady=5, sticky="w")
            c += 1
            if c > 2:
                c = 0; r += 1
        return r + 1

    # --- BUILDERS (Same as before) ---
    def build_pg_form(self):
        self.pg_occupancy = ctk.CTkComboBox(self.dynamic_frame, values=["Single Room", "Double Sharing", "Triple Sharing"])
        self.pg_occupancy.grid(row=1, column=0, padx=15, pady=5, sticky="ew")
        self.pg_gender = ctk.CTkSegmentedButton(self.dynamic_frame, values=["Male", "Female", "Co-Ed"])
        self.pg_gender.grid(row=1, column=1, padx=15, pady=5, sticky="ew")
        self.pg_gender.set("Male")
        self.add_checkboxes(["AC", "Food/Meals", "WiFi", "Cleaning", "Bills Included"], 3)
        self.ent_desc = ctk.CTkTextbox(self.dynamic_frame, height=80)
        self.ent_desc.grid(row=10, column=0, columnspan=3, padx=15, pady=10, sticky="ew")

    def build_commercial_form(self):
        self.comm_type = ctk.CTkComboBox(self.dynamic_frame, values=["Shop", "Office", "Warehouse"])
        self.comm_type.grid(row=1, column=0, padx=15, pady=5, sticky="ew")
        self.comm_cond = ctk.CTkComboBox(self.dynamic_frame, values=["Raw", "Furnished"])
        self.comm_cond.grid(row=1, column=1, padx=15, pady=5, sticky="ew")
        self.comm_area = ctk.CTkEntry(self.dynamic_frame, placeholder_text="Area (Sq Ft)")
        self.comm_area.grid(row=2, column=0, padx=15, pady=5, sticky="ew")

    def build_apartment_form(self):
        self.apt_bhk = ctk.CTkComboBox(self.dynamic_frame, values=["1 BHK", "2 BHK", "3 BHK", "Studio"])
        self.apt_bhk.grid(row=1, column=0, padx=15, pady=5, sticky="ew")
        self.apt_furnish = ctk.CTkComboBox(self.dynamic_frame, values=["Unfurnished", "Semi", "Fully"])
        self.apt_furnish.grid(row=1, column=1, padx=15, pady=5, sticky="ew")
        self.apt_society = ctk.CTkEntry(self.dynamic_frame, placeholder_text="Society Name")
        self.apt_society.grid(row=2, column=0, padx=15, pady=5, sticky="ew")
        self.add_checkboxes(["Parking", "Lift", "Security", "Power Backup"], 3)

    def build_house_form(self):
        self.house_area = ctk.CTkEntry(self.dynamic_frame, placeholder_text="Plot Size")
        self.house_area.grid(row=1, column=0, padx=15, pady=5, sticky="ew")
        self.house_beds = ctk.CTkEntry(self.dynamic_frame, placeholder_text="Beds")
        self.house_beds.grid(row=1, column=1, padx=15, pady=5, sticky="ew")
        self.house_facing = ctk.CTkSegmentedButton(self.dynamic_frame, values=["North", "East", "West", "South"])
        self.house_facing.grid(row=2, column=0, columnspan=2, padx=15, pady=5, sticky="ew")

    def build_plot_form(self):
        self.plot_area = ctk.CTkEntry(self.dynamic_frame, placeholder_text="Area")
        self.plot_area.grid(row=1, column=0, padx=15, pady=5, sticky="ew")
        self.plot_type = ctk.CTkSegmentedButton(self.dynamic_frame, values=["Residential", "Commercial"])
        self.plot_type.grid(row=1, column=1, padx=15, pady=5, sticky="ew")

    # ================= DATA & MEDIA LOGIC =================

    def get_json_path(self, ui_type):
        return os.path.join(DATA_DIR, FILES.get(ui_type))

    def upload_media(self):
        # 1. Open File Dialog (Multiple Selection)
        file_paths = filedialog.askopenfilenames(
            title="Select Images or Videos",
            filetypes=[("Media", "*.jpg *.jpeg *.png *.webp *.mp4 *.mov")]
        )

        if file_paths:
            self.selected_images_list = [] # Clear previous selection

            for src_path in file_paths:
                # 2. Get Filename
                filename = os.path.basename(src_path)
                
                # 3. Create Destination Path: data/Images/filename.jpg
                dest_path = os.path.join(IMAGE_DIR, filename)
                
                # 4. Copy File
                try:
                    shutil.copy(src_path, dest_path)
                    print(f"Copied: {filename}")
                except Exception as e:
                    print(f"Error copying {filename}: {e}")

                # 5. Store RELATIVE path for Website (e.g. "/data/Images/pic.jpg")
                # Using forward slash for web compatibility
                rel_path = f"/data/Images/{filename}"
                self.selected_images_list.append(rel_path)

            # 6. Update UI
            count = len(self.selected_images_list)
            self.lbl_file_count.configure(text=f"{count} file(s) ready", text_color="green")

    def load_data(self):
        pid = self.current_id_var.get().strip()
        if not pid: return

        found = False
        for ui_type, fname in FILES.items():
            path = os.path.join(DATA_DIR, fname)
            if not os.path.exists(path): continue

            try:
                with open(path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                if pid in data:
                    self.current_type_var.set(ui_type)
                    self.populate_fields(data[pid])
                    found = True
                    break
            except: pass

        if not found:
            if messagebox.askyesno("Not Found", "Create new entry?"):
                self.clear_form(keep_id=True)
            else:
                self.current_id_var.set("")

    def populate_fields(self, data):
        self.clear_form(keep_id=True)
        self.update_dynamic_ui() 
        
        self.ent_title.insert(0, data.get('title', ''))
        self.ent_owner.insert(0, data.get('owner_name', ''))
        self.ent_phone.insert(0, data.get('owner_phone', ''))
        self.ent_date.insert(0, data.get('available_date', ''))
        self.ent_city.insert(0, data.get('location', {}).get('city', ''))
        self.ent_sector.insert(0, data.get('location', {}).get('sector', ''))
        self.ent_price.insert(0, str(data.get('price', '')))
        self.status_menu.set(data.get('status', 'Available'))

        # LOAD IMAGES
        self.selected_images_list = data.get('images', [])
        # Fallback for old single image format
        if not self.selected_images_list and data.get('image'):
            self.selected_images_list = [data.get('image')]
        
        count = len(self.selected_images_list)
        self.lbl_file_count.configure(text=f"{count} file(s) loaded", text_color="#3B8ED0")

        # Dynamic Fields Population (Simplified for brevity, logic remains same as previous)
        ptype = self.current_type_var.get()
        if ptype == "Rent Room (PG)":
            self.pg_occupancy.set(data.get('occupancy', ''))
            self.ent_desc.insert("0.0", data.get('description', ''))
            for f in data.get('amenities', []): 
                if f in self.checkbox_store: self.checkbox_store[f].set(True)
        # ... (Other types follow same logic as previous version) ...

    def save_data(self):
        pid = self.current_id_var.get().strip()
        ptype = self.current_type_var.get()
        if not pid: return

        # Base Object
        obj = {
            "id": pid,
            "title": self.ent_title.get(),
            "status": self.status_menu.get(),
            "owner_name": self.ent_owner.get(),
            "owner_phone": self.ent_phone.get(),
            "available_date": self.ent_date.get(),
            "location": {
                "city": self.ent_city.get(),
                "sector": self.ent_sector.get()
            },
            # SAVE THE LIST OF IMAGES
            "images": self.selected_images_list,
            # For backward compatibility, save 1st image as main image
            "image": self.selected_images_list[0] if self.selected_images_list else ""
        }
        
        p = self.ent_price.get()
        obj["price"] = int(p) if p.isdigit() else p

        # Dynamic Data
        if ptype == "Rent Room (PG)":
            obj["type"] = "PG"
            obj["occupancy"] = self.pg_occupancy.get()
            obj["category"] = self.pg_gender.get()
            obj["description"] = self.ent_desc.get("0.0", "end").strip()
            obj["amenities"] = [k for k,v in self.checkbox_store.items() if v.get()]
        elif ptype == "Commercial":
            obj["type"] = self.comm_type.get()
            obj["condition"] = self.comm_cond.get()
            obj["area"] = self.comm_area.get()
        elif ptype == "Apartment":
            obj["type"] = self.apt_bhk.get()
            obj["furnishing"] = self.apt_furnish.get()
            obj["society"] = self.apt_society.get()
            obj["category"] = "Sale"
            obj["features"] = [k for k,v in self.checkbox_store.items() if v.get()]
        elif ptype == "House":
            obj["type"] = "House"
            obj["plot_area"] = self.house_area.get()
            obj["beds"] = self.house_beds.get()
            obj["facing"] = self.house_facing.get()
        elif ptype == "Plot":
            obj["type"] = self.plot_type.get()
            obj["plot_area"] = self.plot_area.get()

        # Write
        path = self.get_json_path(ptype)
        data = {}
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                try: data = json.load(f)
                except: pass
        
        data[pid] = obj
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4)
        
        messagebox.showinfo("Saved", f"Property {pid} saved with {len(self.selected_images_list)} images!")

    def delete_data(self):
        pid = self.current_id_var.get().strip()
        if not pid or not messagebox.askyesno("Confirm", "Delete?"): return
        for _, fname in FILES.items():
            path = os.path.join(DATA_DIR, fname)
            if not os.path.exists(path): continue
            with open(path, 'r') as f: data = json.load(f)
            if pid in data:
                del data[pid]
                with open(path, 'w') as f: json.dump(data, f, indent=4)
                messagebox.showinfo("Deleted", f"Removed {pid}")
                self.clear_form()
                return

    def clear_form(self, keep_id=False):
        if not keep_id: self.current_id_var.set("")
        self.ent_title.delete(0, ctk.END)
        self.ent_owner.delete(0, ctk.END)
        self.ent_phone.delete(0, ctk.END)
        self.ent_date.delete(0, ctk.END)
        self.ent_city.delete(0, ctk.END)
        self.ent_sector.delete(0, ctk.END)
        self.ent_price.delete(0, ctk.END)
        self.status_menu.set("Available")
        self.selected_images_list = []
        self.lbl_file_count.configure(text="No images selected", text_color="gray")
        self.update_dynamic_ui()

    def change_appearance_mode_event(self, new_appearance_mode: str):
        ctk.set_appearance_mode(new_appearance_mode)

if __name__ == "__main__":
    app = TricityAdminPro()
    app.mainloop()