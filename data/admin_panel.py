import customtkinter as ctk
from tkinter import filedialog, messagebox
import json
import os
import shutil
import random  # <--- NEW: Needed for random numbers
from datetime import datetime

# --- CONFIGURATION & THEME ---
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

DATA_DIR = "data"
IMAGE_DIR = os.path.join(DATA_DIR, "Images")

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
        self.geometry("1200x800")
        
        # Grid Layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Variables
        self.current_id_var = ctk.StringVar()
        self.current_type_var = ctk.StringVar(value="Apartment")
        self.checkbox_store = {} 
        self.selected_images_list = [] 
        self.all_data_cache = {} 

        # --- LEFT SIDEBAR ---
        self.sidebar = ctk.CTkFrame(self, width=280, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(6, weight=1) 

        # 1. Title Area
        ctk.CTkLabel(self.sidebar, text="TRICITY RENT", font=ctk.CTkFont(size=20, weight="bold")).grid(row=0, column=0, padx=20, pady=(20, 5))
        ctk.CTkLabel(self.sidebar, text="ADMIN CONSOLE", text_color="gray", font=ctk.CTkFont(size=12)).grid(row=1, column=0, padx=20, pady=(0, 10))

        # 2. Search & ID Generation Block
        
        # Container for ID inputs
        id_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        id_frame.grid(row=2, column=0, padx=10, pady=5, sticky="ew")
        
        # ID Entry Box
        self.entry_search = ctk.CTkEntry(id_frame, placeholder_text="Property ID", textvariable=self.current_id_var, width=140)
        self.entry_search.pack(side="left", padx=(5,5))
        
        # Auto Gen Button (NEW)
        ctk.CTkButton(id_frame, text="✨ Auto ID", width=60, command=self.generate_auto_id, fg_color="#D35400", hover_color="#A04000").pack(side="right", padx=(0,5))
        
        # Find / Clear Buttons
        btn_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        btn_frame.grid(row=3, column=0, padx=20, pady=5, sticky="ew")
        ctk.CTkButton(btn_frame, text="🔍 Find", width=80, command=self.manual_search, fg_color="#3B8ED0").pack(side="left", padx=2)
        ctk.CTkButton(btn_frame, text="✖ Clear", width=80, command=self.clear_form, fg_color="transparent", border_width=1, text_color="gray").pack(side="right", padx=2)

        ctk.CTkLabel(self.sidebar, text="ALL PROPERTIES LIST", text_color="gray", font=ctk.CTkFont(size=11, weight="bold")).grid(row=5, column=0, pady=(15,5))

        # 3. SCROLLABLE LIST OF PROPERTIES
        self.property_list_frame = ctk.CTkScrollableFrame(self.sidebar, fg_color="transparent")
        self.property_list_frame.grid(row=6, column=0, padx=10, pady=5, sticky="nsew")

        # 4. Action Buttons (Bottom)
        action_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        action_frame.grid(row=7, column=0, padx=20, pady=20, sticky="ew")
        
        ctk.CTkButton(action_frame, text="💾 SAVE / UPDATE", command=self.save_data_with_check, fg_color="#2CC985", hover_color="#229662", font=ctk.CTkFont(weight="bold")).pack(fill="x", pady=5)
        ctk.CTkButton(action_frame, text="🗑 DELETE", command=self.delete_data, fg_color="#C0392B", hover_color="#922B21").pack(fill="x", pady=5)

        # 5. Appearance
        self.appearance_mode_optionemenu = ctk.CTkOptionMenu(self.sidebar, values=["Dark", "Light"], command=self.change_appearance_mode_event)
        self.appearance_mode_optionemenu.grid(row=8, column=0, padx=20, pady=20)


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

        # INITIAL DATA LOAD
        self.refresh_sidebar_list()

    # ================= NEW: AUTO ID GENERATOR =================

    def generate_auto_id(self):
        """Generates a random ID based on the selected type"""
        ptype = self.current_type_var.get()
        
        # 1. Define Prefixes
        prefix_map = {
            "Apartment": "APT",
            "House": "HSE",
            "Rent Room (PG)": "PG",
            "Commercial": "COM",
            "Plot": "PLT"
        }
        
        prefix = prefix_map.get(ptype, "GEN") # Default to GEN if unknown
        
        # 2. Generate Unique Number
        while True:
            rand_num = random.randint(1000, 9999) # Random 4 digit number
            new_id = f"{prefix}-{rand_num}"
            
            # Check if this ID already exists in our cache to avoid duplicates
            if new_id not in self.all_data_cache:
                break
        
        # 3. Set the ID
        self.current_id_var.set(new_id)
        
        # Flash visual feedback (optional console print)
        print(f"Generated ID: {new_id}")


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
        self.lbl_file_count = ctk.CTkLabel(card, text="No images selected", text_color="gray")
        self.lbl_file_count.grid(row=1, column=1, padx=5)
        ctk.CTkButton(card, text="📂 Upload Images", width=150, command=self.upload_media).grid(row=1, column=2, padx=15)
        card.grid_columnconfigure(0, weight=1)
        card.grid_columnconfigure(1, weight=1)

    # ================= SIDEBAR & LIST LOGIC =================

    def refresh_sidebar_list(self):
        for widget in self.property_list_frame.winfo_children():
            widget.destroy()
        
        self.all_data_cache = {}

        for ui_type, fname in FILES.items():
            path = os.path.join(DATA_DIR, fname)
            if not os.path.exists(path): continue
            
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for pid, pdata in data.items():
                        self.all_data_cache[pid] = {"data": pdata, "type": ui_type}
            except: pass

        if not self.all_data_cache:
            ctk.CTkLabel(self.property_list_frame, text="No properties found").pack()
            return

        sorted_ids = sorted(self.all_data_cache.keys())

        for pid in sorted_ids:
            item = self.all_data_cache[pid]
            p_title = item['data'].get('title', 'No Title')
            
            btn = ctk.CTkButton(
                self.property_list_frame, 
                text=f"{pid} | {p_title[:18]}...", 
                anchor="w",
                fg_color="#2B2B2B", 
                hover_color="#444",
                height=35,
                command=lambda i=pid: self.load_from_sidebar(i)
            )
            btn.pack(fill="x", pady=2)

    def load_from_sidebar(self, pid):
        if pid in self.all_data_cache:
            info = self.all_data_cache[pid]
            self.current_id_var.set(pid)
            self.current_type_var.set(info['type'])
            self.populate_fields(info['data'])

    def manual_search(self):
        pid = self.current_id_var.get().strip()
        if not pid: return
        self.load_from_sidebar(pid)

    # ================= FORM DYNAMIC LOGIC =================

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

    # ================= DATA HANDLING =================

    def get_json_path(self, ui_type):
        return os.path.join(DATA_DIR, FILES.get(ui_type))

    def upload_media(self):
        file_paths = filedialog.askopenfilenames(title="Select Images", filetypes=[("Media", "*.jpg *.jpeg *.png *.webp")])
        if file_paths:
            self.selected_images_list = []
            for src_path in file_paths:
                filename = os.path.basename(src_path)
                dest_path = os.path.join(IMAGE_DIR, filename)
                try:
                    shutil.copy(src_path, dest_path)
                except Exception: pass
                self.selected_images_list.append(f"/data/images/{filename}")
            
            self.lbl_file_count.configure(text=f"{len(self.selected_images_list)} file(s) ready", text_color="green")

    def populate_fields(self, data):
        self.ent_title.delete(0, ctk.END)
        self.ent_owner.delete(0, ctk.END)
        self.ent_phone.delete(0, ctk.END)
        self.ent_date.delete(0, ctk.END)
        self.ent_city.delete(0, ctk.END)
        self.ent_sector.delete(0, ctk.END)
        self.ent_price.delete(0, ctk.END)
        self.update_dynamic_ui() 

        self.ent_title.insert(0, data.get('title', ''))
        self.ent_owner.insert(0, data.get('owner_name', ''))
        self.ent_phone.insert(0, data.get('owner_phone', ''))
        self.ent_date.insert(0, data.get('available_date', ''))
        self.ent_city.insert(0, data.get('location', {}).get('city', ''))
        self.ent_sector.insert(0, data.get('location', {}).get('sector', ''))
        self.ent_price.insert(0, str(data.get('price', '')))
        self.status_menu.set(data.get('status', 'Available'))

        self.selected_images_list = data.get('images', [])
        if not self.selected_images_list and data.get('image'):
            self.selected_images_list = [data.get('image')]
        self.lbl_file_count.configure(text=f"{len(self.selected_images_list)} file(s) loaded", text_color="#3B8ED0")

        ptype = self.current_type_var.get()
        if ptype == "Rent Room (PG)":
            self.pg_occupancy.set(data.get('occupancy', ''))
            self.ent_desc.insert("0.0", data.get('description', ''))
            for f in data.get('amenities', []): 
                if f in self.checkbox_store: self.checkbox_store[f].set(True)
        elif ptype == "Commercial":
            self.comm_type.set(data.get('type', 'Shop'))
            self.comm_cond.set(data.get('condition', 'Raw'))
            self.comm_area.insert(0, data.get('area', ''))
        elif ptype == "Apartment":
            self.apt_bhk.set(data.get('type', ''))
            self.apt_furnish.set(data.get('furnishing', ''))
            self.apt_society.insert(0, data.get('society', ''))
            for f in data.get('features', []): 
                if f in self.checkbox_store: self.checkbox_store[f].set(True)
        elif ptype == "House":
            self.house_area.insert(0, data.get('plot_area', ''))
            self.house_beds.insert(0, data.get('beds', ''))
            self.house_facing.set(data.get('facing', 'North'))
        elif ptype == "Plot":
            self.plot_type.set(data.get('type', 'Residential'))
            self.plot_area.insert(0, data.get('plot_area', ''))

    # ================= SAVE & DELETE LOGIC =================

    def save_data_with_check(self):
        pid = self.current_id_var.get().strip()
        if not pid:
            messagebox.showerror("Error", "Property ID is required!")
            return

        if pid in self.all_data_cache:
            existing_type = self.all_data_cache[pid]['type']
            msg = f"Property ID '{pid}' already exists in '{existing_type}'.\n\nOverwrite/Update?"
            if not messagebox.askyesno("Duplicate Found", msg):
                return 

        self.perform_save(pid)

    def perform_save(self, pid):
        ptype = self.current_type_var.get()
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
            "images": self.selected_images_list,
            "image": self.selected_images_list[0] if self.selected_images_list else ""
        }
        
        p = self.ent_price.get()
        obj["price"] = int(p) if p.isdigit() else p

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

        path = self.get_json_path(ptype)
        data = {}
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                try: data = json.load(f)
                except: pass
        
        data[pid] = obj
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4)
        
        messagebox.showinfo("Success", f"Property {pid} saved!")
        self.refresh_sidebar_list()

    def delete_data(self):
        pid = self.current_id_var.get().strip()
        if not pid or not messagebox.askyesno("Confirm Delete", f"Delete ID: {pid}?"): return

        deleted = False
        for _, fname in FILES.items():
            path = os.path.join(DATA_DIR, fname)
            if not os.path.exists(path): continue
            with open(path, 'r', encoding='utf-8') as f: data = json.load(f)
            if pid in data:
                del data[pid]
                with open(path, 'w', encoding='utf-8') as f: json.dump(data, f, indent=4)
                deleted = True
                break
        
        if deleted:
            messagebox.showinfo("Deleted", f"Removed {pid}")
            self.clear_form()
            self.refresh_sidebar_list()
        else:
            messagebox.showwarning("Not Found", "ID not found.")

    def clear_form(self, keep_id=False):
        if not keep_id: self.current_id_var.set("")
        self.ent_title.delete(0, ctk.END)
        self.ent_owner.delete(0, ctk.END)
        self.ent_phone.delete(0, ctk.END)
        self.ent_date.delete(0,      ctk.END)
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