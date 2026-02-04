import customtkinter as ctk
from tkinter import filedialog, messagebox
import json
import os
from datetime import datetime

# --- CONFIGURATION & THEME ---
ctk.set_appearance_mode("Dark")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"

DATA_DIR = "data"
# Map UI Names to Files
FILES = {
    "Apartment": "apartments.json",
    "House": "villas.json",
    "Rent Room (PG)": "pgdata.json",
    "Commercial": "offices.json",
    "Plot": "plots.json"
}

# Ensure directory exists
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

class TricityAdminPro(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window Setup
        self.title("TricityRent | Professional CMS")
        self.geometry("1100x750")
        
        # Grid Layout (Sidebar vs Main)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Variables
        self.current_id_var = ctk.StringVar()
        self.current_type_var = ctk.StringVar(value="Apartment")
        self.checkbox_store = {} # Stores references to checkbox widgets

        # --- LEFT SIDEBAR ---
        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(8, weight=1)

        # Logo / Title
        ctk.CTkLabel(self.sidebar, text="TRICITY RENT", font=ctk.CTkFont(size=20, weight="bold")).grid(row=0, column=0, padx=20, pady=(20, 10))
        ctk.CTkLabel(self.sidebar, text="ADMIN CONSOLE", font=ctk.CTkFont(size=12, text_color="gray")).grid(row=1, column=0, padx=20, pady=(0, 20))

        # Search Block
        self.entry_search = ctk.CTkEntry(self.sidebar, placeholder_text="Enter Property ID...", textvariable=self.current_id_var)
        self.entry_search.grid(row=2, column=0, padx=20, pady=10)
        
        ctk.CTkButton(self.sidebar, text="SEARCH / EDIT", command=self.load_data, fg_color="#3B8ED0").grid(row=3, column=0, padx=20, pady=5)
        ctk.CTkButton(self.sidebar, text="CLEAR FORM", command=self.clear_form, fg_color="transparent", border_width=2, text_color=("gray10", "#DCE4EE")).grid(row=4, column=0, padx=20, pady=5)

        # Separator
        ctk.CTkLabel(self.sidebar, text="-----------------", text_color="gray").grid(row=5, column=0, pady=10)

        # Save Actions
        ctk.CTkButton(self.sidebar, text="SAVE PROPERTY", command=self.save_data, fg_color="#2CC985", hover_color="#229662", font=ctk.CTkFont(weight="bold")).grid(row=6, column=0, padx=20, pady=15)
        ctk.CTkButton(self.sidebar, text="DELETE ENTRY", command=self.delete_data, fg_color="#C0392B", hover_color="#922B21").grid(row=7, column=0, padx=20, pady=5)

        # Appearance Mode
        self.appearance_mode_label = ctk.CTkLabel(self.sidebar, text="Appearance Mode:", anchor="w")
        self.appearance_mode_label.grid(row=9, column=0, padx=20, pady=(10, 0))
        self.appearance_mode_optionemenu = ctk.CTkOptionMenu(self.sidebar, values=["Light", "Dark", "System"],
                                                                       command=self.change_appearance_mode_event)
        self.appearance_mode_optionemenu.set("Dark")
        self.appearance_mode_optionemenu.grid(row=10, column=0, padx=20, pady=(10, 20))


        # --- MAIN CONTENT AREA (Scrollable) ---
        self.main_frame = ctk.CTkScrollableFrame(self, label_text="Property Details Form")
        self.main_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_columnconfigure(1, weight=1)

        # --- FORM BUILDING ---
        
        # 1. CATEGORY SELECTOR
        self.create_header_card()
        
        # 2. SECTION 1: OWNER & BASIC
        self.create_owner_card()
        
        # 3. SECTION 7: LOCATION (Moved up)
        self.create_location_card()

        # 4. DYNAMIC SECTION (Changes based on Category)
        self.dynamic_frame = ctk.CTkFrame(self.main_frame)
        self.dynamic_frame.grid(row=3, column=0, columnspan=2, pady=10, sticky="ew")
        self.update_dynamic_ui() # Initialize

        # 5. MEDIA
        self.create_media_card()

    # ================= UI COMPONENTS =================

    def create_header_card(self):
        card = ctk.CTkFrame(self.main_frame)
        card.grid(row=0, column=0, columnspan=2, pady=(0,10), sticky="ew")
        
        ctk.CTkLabel(card, text="Property Type (Select First):", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=15, pady=15)
        
        self.type_menu = ctk.CTkOptionMenu(card, 
                                           values=list(FILES.keys()), 
                                           variable=self.current_type_var,
                                           command=self.update_dynamic_ui,
                                           width=200)
        self.type_menu.pack(side="left", padx=10, pady=15)
        
        self.status_menu = ctk.CTkOptionMenu(card, values=["Available", "New Launch", "Rent", "Sale", "Sold Out"], width=150, fg_color="#E67E22", button_color="#D35400")
        self.status_menu.pack(side="right", padx=15, pady=15)
        ctk.CTkLabel(card, text="Status Badge:", text_color="orange").pack(side="right")

    def create_owner_card(self):
        card = ctk.CTkFrame(self.main_frame)
        card.grid(row=1, column=0, columnspan=2, pady=5, sticky="ew")
        
        ctk.CTkLabel(card, text="SECTION 1: OWNER DETAILS", text_color="gray", font=ctk.CTkFont(size=10, weight="bold")).grid(row=0, column=0, sticky="w", padx=15, pady=5)
        
        self.ent_owner = ctk.CTkEntry(card, placeholder_text="Full Name")
        self.ent_owner.grid(row=1, column=0, padx=15, pady=5, sticky="ew")
        
        self.ent_phone = ctk.CTkEntry(card, placeholder_text="Phone Number")
        self.ent_phone.grid(row=1, column=1, padx=15, pady=5, sticky="ew")
        
        self.ent_date = ctk.CTkEntry(card, placeholder_text="Available From (DD/MM/YYYY)")
        self.ent_date.grid(row=1, column=2, padx=15, pady=5, sticky="ew")
        
        card.grid_columnconfigure(0, weight=1)
        card.grid_columnconfigure(1, weight=1)
        card.grid_columnconfigure(2, weight=1)

    def create_location_card(self):
        card = ctk.CTkFrame(self.main_frame)
        card.grid(row=2, column=0, columnspan=2, pady=5, sticky="ew")
        
        ctk.CTkLabel(card, text="SECTION 7: LOCATION & TITLE", text_color="gray", font=ctk.CTkFont(size=10, weight="bold")).grid(row=0, column=0, sticky="w", padx=15, pady=5)
        
        self.ent_title = ctk.CTkEntry(card, placeholder_text="Listing Headline / Title (e.g. Luxury 3BHK in Mohali)", height=35)
        self.ent_title.grid(row=1, column=0, columnspan=2, padx=15, pady=5, sticky="ew")
        
        self.ent_city = ctk.CTkEntry(card, placeholder_text="City / Locality")
        self.ent_city.grid(row=2, column=0, padx=15, pady=5, sticky="ew")
        
        self.ent_sector = ctk.CTkEntry(card, placeholder_text="Address / Landmark")
        self.ent_sector.grid(row=2, column=1, padx=15, pady=5, sticky="ew")
        
        card.grid_columnconfigure(0, weight=1)
        card.grid_columnconfigure(1, weight=1)

    def create_media_card(self):
        card = ctk.CTkFrame(self.main_frame)
        card.grid(row=4, column=0, columnspan=2, pady=5, sticky="ew")
        
        ctk.CTkLabel(card, text="MEDIA & PRICING", text_color="gray", font=ctk.CTkFont(size=10, weight="bold")).grid(row=0, column=0, sticky="w", padx=15, pady=5)
        
        self.ent_price = ctk.CTkEntry(card, placeholder_text="Price (₹ Amount or 'On Request')")
        self.ent_price.grid(row=1, column=0, padx=15, pady=10, sticky="ew")
        
        self.ent_image = ctk.CTkEntry(card, placeholder_text="Image Path / URL")
        self.ent_image.grid(row=1, column=1, padx=(15,5), pady=10, sticky="ew")
        
        ctk.CTkButton(card, text="📁", width=40, command=self.browse_image).grid(row=1, column=2, padx=(0,15))
        
        card.grid_columnconfigure(0, weight=1)
        card.grid_columnconfigure(1, weight=2)

    # ================= DYNAMIC LOGIC =================

    def update_dynamic_ui(self, choice=None):
        # 1. Clear Frame
        for widget in self.dynamic_frame.winfo_children():
            widget.destroy()
        self.checkbox_store = {} # Reset checkbox storage

        ptype = self.current_type_var.get()
        
        # 2. Header
        ctk.CTkLabel(self.dynamic_frame, text=f"SPECIFIC DETAILS FOR: {ptype.upper()}", 
                     text_color="#3B8ED0", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, padx=15, pady=10, sticky="w")

        # 3. Build UI based on Type
        if ptype == "Rent Room (PG)":
            self.build_pg_form()
        elif ptype == "Commercial":
            self.build_commercial_form()
        elif ptype == "Apartment":
            self.build_apartment_form()
        elif ptype == "House":
            self.build_house_form()
        elif ptype == "Plot":
            self.build_plot_form()

    def add_checkboxes(self, features, row_start):
        # Helper to create a grid of checkboxes
        r = row_start
        c = 0
        for feat in features:
            var = ctk.BooleanVar()
            self.checkbox_store[feat] = var
            chk = ctk.CTkCheckBox(self.dynamic_frame, text=feat, variable=var)
            chk.grid(row=r, column=c, padx=15, pady=5, sticky="w")
            c += 1
            if c > 2: # 3 columns
                c = 0
                r += 1
        return r + 1

    def build_pg_form(self):
        # Dropdowns
        self.pg_occupancy = ctk.CTkComboBox(self.dynamic_frame, values=["Single Room", "Double Sharing", "Triple Sharing"])
        self.pg_occupancy.grid(row=1, column=0, padx=15, pady=5, sticky="ew")
        self.pg_occupancy.set("Select Occupancy")

        self.pg_gender = ctk.CTkSegmentedButton(self.dynamic_frame, values=["Male", "Female", "Co-Ed"])
        self.pg_gender.grid(row=1, column=1, padx=15, pady=5, sticky="ew")
        self.pg_gender.set("Male")

        # Checkboxes
        ctk.CTkLabel(self.dynamic_frame, text="Amenities Included:").grid(row=2, column=0, padx=15, pady=(10,0), sticky="w")
        feats = ["AC", "Food/Meals", "Daily Cleaning", "WiFi/Internet", "Electricity Bill", "Geyser", "Power Backup", "Fridge"]
        next_row = self.add_checkboxes(feats, 3)

        # Description
        self.ent_desc = ctk.CTkTextbox(self.dynamic_frame, height=80)
        self.ent_desc.grid(row=next_row, column=0, columnspan=3, padx=15, pady=10, sticky="ew")
        self.ent_desc.insert("0.0", "Description...")

    def build_commercial_form(self):
        self.comm_type = ctk.CTkComboBox(self.dynamic_frame, values=["Shop/Showroom", "Office Space", "Warehouse"])
        self.comm_type.grid(row=1, column=0, padx=15, pady=5, sticky="ew")
        
        self.comm_cond = ctk.CTkComboBox(self.dynamic_frame, values=["Raw / Bare Shell", "Furnished / Ready"])
        self.comm_cond.grid(row=1, column=1, padx=15, pady=5, sticky="ew")

        self.comm_floor = ctk.CTkSegmentedButton(self.dynamic_frame, values=["Basement", "Ground", "Upper Floor"])
        self.comm_floor.grid(row=2, column=0, padx=15, pady=5, sticky="ew")

        self.comm_area = ctk.CTkEntry(self.dynamic_frame, placeholder_text="Carpet Area (Sq Ft)")
        self.comm_area.grid(row=2, column=1, padx=15, pady=5, sticky="ew")

    def build_apartment_form(self):
        self.apt_bhk = ctk.CTkComboBox(self.dynamic_frame, values=["1 BHK", "2 BHK", "3 BHK", "4 BHK", "Studio"])
        self.apt_bhk.grid(row=1, column=0, padx=15, pady=5, sticky="ew")
        self.apt_bhk.set("3 BHK")

        self.apt_furnish = ctk.CTkComboBox(self.dynamic_frame, values=["Unfurnished", "Semi-Furnished", "Fully Furnished"])
        self.apt_furnish.grid(row=1, column=1, padx=15, pady=5, sticky="ew")

        self.apt_floor = ctk.CTkEntry(self.dynamic_frame, placeholder_text="Floor Number")
        self.apt_floor.grid(row=2, column=0, padx=15, pady=5, sticky="ew")

        self.apt_society = ctk.CTkEntry(self.dynamic_frame, placeholder_text="Society / Project Name")
        self.apt_society.grid(row=2, column=1, padx=15, pady=5, sticky="ew")

        ctk.CTkLabel(self.dynamic_frame, text="Facilities:").grid(row=3, column=0, padx=15, pady=(10,0), sticky="w")
        self.add_checkboxes(["Car Parking", "Lift / Elevator", "Gated Security", "Club House", "Power Backup"], 4)

    def build_house_form(self):
        self.house_area = ctk.CTkEntry(self.dynamic_frame, placeholder_text="Plot Size (Sq.Yards)")
        self.house_area.grid(row=1, column=0, padx=15, pady=5, sticky="ew")
        
        self.house_beds = ctk.CTkEntry(self.dynamic_frame, placeholder_text="Total Bedrooms")
        self.house_beds.grid(row=1, column=1, padx=15, pady=5, sticky="ew")

        self.house_floors = ctk.CTkEntry(self.dynamic_frame, placeholder_text="Total Floors")
        self.house_floors.grid(row=2, column=0, padx=15, pady=5, sticky="ew")

        self.house_age = ctk.CTkComboBox(self.dynamic_frame, values=["Brand New", "Old Construction", "Under Construction"])
        self.house_age.grid(row=2, column=1, padx=15, pady=5, sticky="ew")

        ctk.CTkLabel(self.dynamic_frame, text="Facing (Vastu):").grid(row=3, column=0, padx=15, sticky="w")
        self.house_facing = ctk.CTkSegmentedButton(self.dynamic_frame, values=["North", "East", "West", "South", "Corner"])
        self.house_facing.grid(row=4, column=0, columnspan=2, padx=15, pady=5, sticky="ew")

    def build_plot_form(self):
        self.plot_area = ctk.CTkEntry(self.dynamic_frame, placeholder_text="Plot Area (Sq.Yards / Marla)")
        self.plot_area.grid(row=1, column=0, padx=15, pady=5, sticky="ew")

        self.plot_type = ctk.CTkSegmentedButton(self.dynamic_frame, values=["Residential", "Commercial", "Industrial"])
        self.plot_type.grid(row=1, column=1, padx=15, pady=5, sticky="ew")

        self.plot_dim = ctk.CTkEntry(self.dynamic_frame, placeholder_text="Dimensions (e.g. 30x60)")
        self.plot_dim.grid(row=2, column=0, padx=15, pady=5, sticky="ew")

    # ================= DATA LOGIC =================

    def get_json_path(self, ui_type):
        return os.path.join(DATA_DIR, FILES.get(ui_type))

    def browse_image(self):
        f = filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.png *.webp *.jpeg")])
        if f:
            self.ent_image.delete(0, ctk.END)
            self.ent_image.insert(0, f)

    def load_data(self):
        pid = self.current_id_var.get().strip()
        if not pid: 
            messagebox.showwarning("Warning", "Please enter an ID first.")
            return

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
            if messagebox.askyesno("Not Found", f"ID '{pid}' not found.\nCreate new entry?"):
                self.clear_form(keep_id=True)
            else:
                self.current_id_var.set("")

    def populate_fields(self, data):
        self.clear_form(keep_id=True)
        self.update_dynamic_ui() # Rebuild fields for specific type
        
        # Base
        self.ent_title.insert(0, data.get('title', ''))
        self.ent_owner.insert(0, data.get('owner_name', ''))
        self.ent_phone.insert(0, data.get('owner_phone', ''))
        self.ent_date.insert(0, data.get('available_date', ''))
        self.ent_city.insert(0, data.get('location', {}).get('city', ''))
        self.ent_sector.insert(0, data.get('location', {}).get('sector', ''))
        self.ent_price.insert(0, str(data.get('price', '')))
        self.status_menu.set(data.get('status', 'Available'))

        # Image
        imgs = data.get('images', [])
        if imgs: self.ent_image.insert(0, imgs[0])
        elif data.get('image'): self.ent_image.insert(0, data.get('image'))

        # Dynamic Data
        ptype = self.current_type_var.get()

        if ptype == "Rent Room (PG)":
            self.pg_occupancy.set(data.get('occupancy', 'Single Room'))
            self.pg_gender.set(data.get('category', 'Male'))
            self.ent_desc.insert("0.0", data.get('description', ''))
            for feat in data.get('amenities', []):
                if feat in self.checkbox_store: self.checkbox_store[feat].set(True)

        elif ptype == "Commercial":
            self.comm_type.set(data.get('type', ''))
            self.comm_cond.set(data.get('condition', ''))
            self.comm_floor.set(data.get('floor', ''))
            self.comm_area.insert(0, data.get('area', ''))

        elif ptype == "Apartment":
            self.apt_bhk.set(data.get('type', ''))
            self.apt_furnish.set(data.get('furnishing', ''))
            self.apt_floor.insert(0, data.get('floor_number', ''))
            self.apt_society.insert(0, data.get('society', ''))
            for feat in data.get('features', []):
                if feat in self.checkbox_store: self.checkbox_store[feat].set(True)

        elif ptype == "House":
            self.house_area.insert(0, data.get('plot_area', ''))
            self.house_beds.insert(0, data.get('beds', ''))
            self.house_floors.insert(0, data.get('floors', ''))
            self.house_age.set(data.get('age', ''))
            self.house_facing.set(data.get('facing', 'North'))
        
        elif ptype == "Plot":
            self.plot_area.insert(0, data.get('plot_area', ''))
            self.plot_type.set(data.get('type', ''))
            self.plot_dim.insert(0, data.get('dimensions', ''))

    def save_data(self):
        pid = self.current_id_var.get().strip()
        ptype = self.current_type_var.get()
        if not pid: return

        # 1. Base Object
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
            }
        }
        
        # Price Check
        p = self.ent_price.get()
        obj["price"] = int(p) if p.isdigit() else p

        # Image Check
        img = self.ent_image.get()
        if ptype in ["House", "Plot"]: obj["image"] = img
        else: obj["images"] = [img] if img else []

        # 2. Dynamic Object
        if ptype == "Rent Room (PG)":
            obj["type"] = "PG"
            obj["occupancy"] = self.pg_occupancy.get()
            obj["category"] = self.pg_gender.get()
            obj["description"] = self.ent_desc.get("0.0", "end").strip()
            obj["amenities"] = [k for k,v in self.checkbox_store.items() if v.get()]

        elif ptype == "Commercial":
            obj["type"] = self.comm_type.get()
            obj["floor"] = self.comm_floor.get()
            obj["area"] = self.comm_area.get()
            obj["condition"] = self.comm_cond.get()

        elif ptype == "Apartment":
            obj["type"] = self.apt_bhk.get()
            obj["furnishing"] = self.apt_furnish.get()
            obj["floor_number"] = self.apt_floor.get()
            obj["society"] = self.apt_society.get()
            obj["category"] = "Sale" # Default
            obj["features"] = [k for k,v in self.checkbox_store.items() if v.get()]

        elif ptype == "House":
            obj["type"] = "House"
            obj["plot_area"] = self.house_area.get()
            obj["beds"] = self.house_beds.get()
            obj["floors"] = self.house_floors.get()
            obj["age"] = self.house_age.get()
            obj["facing"] = self.house_facing.get()

        elif ptype == "Plot":
            obj["type"] = self.plot_type.get()
            obj["plot_area"] = self.plot_area.get()
            obj["dimensions"] = self.plot_dim.get()

        # 3. Write
        path = self.get_json_path(ptype)
        data = {}
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                try: data = json.load(f)
                except: pass
        
        data[pid] = obj
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4)
        
        messagebox.showinfo("Saved", f"Property {pid} updated in {FILES[ptype]}")

    def delete_data(self):
        pid = self.current_id_var.get().strip()
        if not pid: return
        if not messagebox.askyesno("Confirm", "Really delete this property?"): return

        for _, fname in FILES.items():
            path = os.path.join(DATA_DIR, fname)
            if not os.path.exists(path): continue
            
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if pid in data:
                del data[pid]
                with open(path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=4)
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
        self.ent_image.delete(0, ctk.END)
        self.ent_price.delete(0, ctk.END)
        self.status_menu.set("Available")
        self.update_dynamic_ui()

    def change_appearance_mode_event(self, new_appearance_mode: str):
        ctk.set_appearance_mode(new_appearance_mode)

if __name__ == "__main__":
    app = TricityAdminPro()
    app.mainloop()