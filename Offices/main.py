import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
import shutil
import re
from datetime import datetime

# --- CONFIGURATION ---
DATA_DIR = "data"
IMAGE_DIR = os.path.join(DATA_DIR, "images")
JSON_FILE = os.path.join(DATA_DIR, "offices.json")

# Ensure directories exist
if not os.path.exists(IMAGE_DIR):
    os.makedirs(IMAGE_DIR)

if not os.path.exists(JSON_FILE):
    with open(JSON_FILE, 'w') as f:
        json.dump([], f)

class OfficePropertyManager:
    def __init__(self, root):
        self.root = root
        self.root.title("Office Property Manager")
        self.root.geometry("1200x800") 
        
        # --- VARIABLES ---
        self.var_id = tk.StringVar()
        self.var_title = tk.StringVar()
        self.var_slug = tk.StringVar()
        self.var_type = tk.StringVar(value="Office")
        self.var_subtype = tk.StringVar(value="Commercial Office Space")
        self.var_status = tk.StringVar(value="For Rent")
        self.var_availability = tk.StringVar(value="Immediate")
        
        self.var_city = tk.StringVar(value="Chandigarh")
        self.var_state = tk.StringVar(value="Chandigarh")
        self.var_sector = tk.StringVar()
        self.var_landmark = tk.StringVar()
        self.var_pincode = tk.StringVar()
        
        self.var_builtup = tk.StringVar(value="0")
        self.var_carpet = tk.StringVar(value="0")
        
        self.var_floor_no = tk.StringVar(value="0")
        self.var_total_floors = tk.StringVar(value="0")
        
        self.var_furnishing = tk.StringVar(value="Semi-Furnished")
        self.var_facing = tk.StringVar(value="North-East")
        self.var_age = tk.StringVar(value="0")
        self.var_ownership = tk.StringVar(value="Freehold")
        
        self.var_rent = tk.StringVar(value="0")
        self.var_deposit = tk.StringVar(value="0")
        self.var_maintenance = tk.StringVar() 
        self.var_price_sqft = tk.StringVar(value="0")
        
        self.var_parking_covered = tk.StringVar(value="0")
        self.var_parking_open = tk.StringVar(value="0")
        
        self.var_dist_airport = tk.StringVar()
        self.var_dist_railway = tk.StringVar()
        self.var_dist_bus = tk.StringVar()
        
        self.var_contact_name = tk.StringVar()
        self.var_contact_type = tk.StringVar(value="Agent")
        self.var_contact_phone = tk.StringVar()
        self.var_contact_email = tk.StringVar()

        # Multi-select storage
        self.features_vars = {}
        self.amenities_vars = {}
        self.suitable_vars = {}
        
        self.image_paths = [] 
        self.created_at = None
        
        # Auto-Slug Trigger
        self.var_title.trace_add("write", self.generate_slug)

        self.setup_ui()
        self.on_new() 
        self.refresh_dashboard() 

    def setup_ui(self):
        # --- HEADER ---
        header_frame = tk.Frame(self.root, bg="#2c3e50", pady=10)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text="Office Property Manager", font=("Arial", 16, "bold"), bg="#2c3e50", fg="white").pack(side="left", padx=20)
        
        tk.Button(header_frame, text="+ New Property", bg="#27ae60", fg="white", font=("Arial", 10, "bold"), 
                  command=self.on_new).pack(side="right", padx=20)

        # --- MAIN SPLIT CONTAINER ---
        main_pane = tk.PanedWindow(self.root, orient="horizontal", sashwidth=5, bg="#ddd")
        main_pane.pack(fill="both", expand=True)

        # === LEFT SIDE: DASHBOARD LIST ===
        self.sidebar = tk.Frame(main_pane, width=300, bg="#f0f0f0")
        main_pane.add(self.sidebar, minsize=250)
        
        # List Header
        tk.Label(self.sidebar, text="Property List", font=("Arial", 10, "bold"), bg="#bdc3c7").pack(fill="x", pady=0)
        
        # Search Bar for List
        search_frame = tk.Frame(self.sidebar)
        search_frame.pack(fill="x", padx=5, pady=5)
        
        tk.Label(search_frame, text="Search:").pack(anchor="w") # Added Label
        self.search_var = tk.StringVar()
        self.search_var.trace("w", self.filter_list)
        tk.Entry(search_frame, textvariable=self.search_var).pack(fill="x") # Fixed: Removed placeholder argument

        # Treeview
        columns = ("ID", "City", "Title")
        self.tree = ttk.Treeview(self.sidebar, columns=columns, show="headings")
        self.tree.heading("ID", text="ID")
        self.tree.heading("City", text="City")
        self.tree.heading("Title", text="Title")
        
        self.tree.column("ID", width=60, anchor="center")
        self.tree.column("City", width=80)
        self.tree.column("Title", width=150)
        
        # Scrollbar for tree
        tree_scroll = ttk.Scrollbar(self.sidebar, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=tree_scroll.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")
        
        # Bind Click
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

        # === RIGHT SIDE: FORM ===
        form_frame_container = tk.Frame(main_pane)
        main_pane.add(form_frame_container, minsize=600)

        # Scrollable Canvas Logic
        canvas = tk.Canvas(form_frame_container)
        scrollbar = ttk.Scrollbar(form_frame_container, orient="vertical", command=canvas.yview)
        self.scrollable_frame = ttk.Frame(canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # --- SECTIONS ---
        self.create_section_basic(self.scrollable_frame)
        self.create_section_location(self.scrollable_frame)
        self.create_section_area_floor(self.scrollable_frame)
        self.create_section_attributes(self.scrollable_frame)
        self.create_section_price(self.scrollable_frame)
        self.create_section_features(self.scrollable_frame)
        self.create_section_amenities(self.scrollable_frame)
        self.create_section_parking_conn(self.scrollable_frame)
        self.create_section_suitable(self.scrollable_frame)
        self.create_section_desc(self.scrollable_frame)
        self.create_section_images(self.scrollable_frame)
        self.create_section_contact(self.scrollable_frame)
        
        # --- FOOTER ---
        footer_frame = tk.Frame(self.scrollable_frame, pady=20)
        footer_frame.pack(fill="x", pady=20)
        
        tk.Button(footer_frame, text="Save Property", bg="#4CAF50", fg="white", font=("Arial", 10, "bold"), command=self.save_property).pack(side="left", padx=20)
        tk.Button(footer_frame, text="Delete", bg="#f44336", fg="white", command=self.delete_property).pack(side="right", padx=20)
        tk.Button(footer_frame, text="Reset Form", command=self.on_new).pack(side="right", padx=5)

    # --- LIST / DASHBOARD LOGIC ---
    def refresh_dashboard(self):
        """Reloads the Treeview from the JSON file."""
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            with open(JSON_FILE, 'r') as f:
                data = json.load(f)
            
            for item in data:
                i_id = item.get("id", "")
                i_city = item.get("location", {}).get("city", "")
                i_title = item.get("title", "")
                self.tree.insert("", "end", values=(i_id, i_city, i_title))
                
        except Exception as e:
            pass

    def filter_list(self, *args):
        """Simple search filter."""
        query = self.search_var.get().lower()
        self.refresh_dashboard()
        
        if not query: return
        
        items = []
        for child in self.tree.get_children():
            values = self.tree.item(child)['values']
            if query in str(values[0]).lower() or query in str(values[1]).lower() or query in str(values[2]).lower():
                pass 
            else:
                self.tree.delete(child)

    def on_tree_select(self, event):
        """Handle click on list item."""
        selected_item = self.tree.selection()
        if selected_item:
            item_values = self.tree.item(selected_item[0])['values']
            selected_id = item_values[0]
            self.load_property(selected_id)

    # --- UI BUILDERS ---
    def create_section_basic(self, parent):
        lf = ttk.LabelFrame(parent, text="1. Basic Info")
        lf.pack(fill="x", padx=10, pady=5)
        
        tk.Label(lf, text="ID:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky="e")
        tk.Entry(lf, textvariable=self.var_id, state="readonly", width=10, font=("Arial", 10, "bold")).grid(row=0, column=1, sticky="w")
        
        ttk.Label(lf, text="Title:").grid(row=1, column=0, sticky="e")
        ttk.Entry(lf, textvariable=self.var_title, width=40).grid(row=1, column=1, columnspan=3, sticky="w")
        
        ttk.Label(lf, text="Slug:").grid(row=2, column=0, sticky="e")
        ttk.Entry(lf, textvariable=self.var_slug, width=40, state="readonly").grid(row=2, column=1, columnspan=3, sticky="w")
        
        ttk.Label(lf, text="Type:").grid(row=3, column=0, sticky="e")
        ttk.Combobox(lf, textvariable=self.var_type, values=["Office", "Shop", "Showroom"]).grid(row=3, column=1, sticky="w")
        
        ttk.Label(lf, text="Sub Type:").grid(row=3, column=2, sticky="e")
        ttk.Combobox(lf, textvariable=self.var_subtype, values=["Commercial Office Space", "IT Park", "Coworking"]).grid(row=3, column=3, sticky="w")

        ttk.Label(lf, text="Status:").grid(row=4, column=0, sticky="e")
        ttk.Combobox(lf, textvariable=self.var_status, values=["For Rent", "For Sale"]).grid(row=4, column=1, sticky="w")
        
        ttk.Label(lf, text="Availability:").grid(row=4, column=2, sticky="e")
        ttk.Combobox(lf, textvariable=self.var_availability, values=["Immediate", "Within 30 Days"]).grid(row=4, column=3, sticky="w")

    def create_section_location(self, parent):
        lf = ttk.LabelFrame(parent, text="2. Location")
        lf.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(lf, text="City:").grid(row=0, column=0, sticky="e")
        ttk.Combobox(lf, textvariable=self.var_city, values=["Chandigarh", "Kharar", "Panchkula (PKL)", "Mohali"]).grid(row=0, column=1, sticky="w")
        
        ttk.Label(lf, text="State:").grid(row=0, column=2, sticky="e")
        ttk.Combobox(lf, textvariable=self.var_state, values=["Chandigarh", "Punjab", "Haryana"]).grid(row=0, column=3, sticky="w")

        ttk.Label(lf, text="Sector:").grid(row=1, column=0, sticky="e")
        ttk.Entry(lf, textvariable=self.var_sector).grid(row=1, column=1, sticky="w")
        
        ttk.Label(lf, text="Landmark:").grid(row=1, column=2, sticky="e")
        ttk.Entry(lf, textvariable=self.var_landmark).grid(row=1, column=3, sticky="w")
        
        ttk.Label(lf, text="Pincode:").grid(row=2, column=0, sticky="e")
        ttk.Entry(lf, textvariable=self.var_pincode).grid(row=2, column=1, sticky="w")

    def create_section_area_floor(self, parent):
        frame = tk.Frame(parent)
        frame.pack(fill="x")
        
        lf3 = ttk.LabelFrame(frame, text="3. Area (Sq.Ft)")
        lf3.pack(side="left", fill="both", expand=True, padx=10, pady=5)
        ttk.Label(lf3, text="Built-up:").grid(row=0, column=0)
        ttk.Entry(lf3, textvariable=self.var_builtup, width=10).grid(row=0, column=1)
        ttk.Label(lf3, text="Carpet:").grid(row=1, column=0)
        ttk.Entry(lf3, textvariable=self.var_carpet, width=10).grid(row=1, column=1)
        
        lf4 = ttk.LabelFrame(frame, text="4. Floors")
        lf4.pack(side="left", fill="both", expand=True, padx=10, pady=5)
        ttk.Label(lf4, text="Floor No:").grid(row=0, column=0)
        ttk.Entry(lf4, textvariable=self.var_floor_no, width=10).grid(row=0, column=1)
        ttk.Label(lf4, text="Total:").grid(row=1, column=0)
        ttk.Entry(lf4, textvariable=self.var_total_floors, width=10).grid(row=1, column=1)

    def create_section_attributes(self, parent):
        lf = ttk.LabelFrame(parent, text="5. Property Attributes")
        lf.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(lf, text="Furnishing:").grid(row=0, column=0)
        ttk.Combobox(lf, textvariable=self.var_furnishing, values=["Unfurnished", "Semi-Furnished", "Fully Furnished"]).grid(row=0, column=1)
        
        ttk.Label(lf, text="Facing:").grid(row=0, column=2)
        ttk.Combobox(lf, textvariable=self.var_facing, values=["North", "South", "East", "West", "North-East"]).grid(row=0, column=3)
        
        ttk.Label(lf, text="Age (Yrs):").grid(row=1, column=0)
        ttk.Entry(lf, textvariable=self.var_age).grid(row=1, column=1)
        
        ttk.Label(lf, text="Ownership:").grid(row=1, column=2)
        ttk.Combobox(lf, textvariable=self.var_ownership, values=["Freehold", "Leasehold"]).grid(row=1, column=3)

    def create_section_price(self, parent):
        lf = ttk.LabelFrame(parent, text="6. Price Details")
        lf.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(lf, text="Rent (₹):").grid(row=0, column=0)
        ttk.Entry(lf, textvariable=self.var_rent).grid(row=0, column=1)
        
        ttk.Label(lf, text="Security (₹):").grid(row=0, column=2)
        ttk.Entry(lf, textvariable=self.var_deposit).grid(row=0, column=3)
        
        ttk.Label(lf, text="Maint (Text):").grid(row=1, column=0)
        ttk.Entry(lf, textvariable=self.var_maintenance).grid(row=1, column=1)
        
        ttk.Label(lf, text="Price/SqFt:").grid(row=1, column=2)
        ttk.Entry(lf, textvariable=self.var_price_sqft).grid(row=1, column=3)

    def create_section_features(self, parent):
        lf = ttk.LabelFrame(parent, text="7. Features")
        lf.pack(fill="x", padx=10, pady=5)
        options = ["Private Cabins", "Conference Room", "Reception Area", "Pantry", "Washroom", "Central AC", "False Ceiling"]
        self.create_checkbox_grid(lf, options, self.features_vars)

    def create_section_amenities(self, parent):
        lf = ttk.LabelFrame(parent, text="8. Amenities")
        lf.pack(fill="x", padx=10, pady=5)
        options = ["24x7 Power Backup", "High-Speed Elevators", "CCTV Surveillance", "Fire Safety", "Visitor Parking", "Security Guard", "Wheelchair Access"]
        self.create_checkbox_grid(lf, options, self.amenities_vars)

    def create_section_parking_conn(self, parent):
        frame = tk.Frame(parent)
        frame.pack(fill="x")
        
        lf9 = ttk.LabelFrame(frame, text="9. Parking")
        lf9.pack(side="left", fill="both", expand=True, padx=10, pady=5)
        ttk.Label(lf9, text="Covered:").pack(anchor="w")
        ttk.Entry(lf9, textvariable=self.var_parking_covered).pack(anchor="w")
        ttk.Label(lf9, text="Open:").pack(anchor="w")
        ttk.Entry(lf9, textvariable=self.var_parking_open).pack(anchor="w")
        
        lf10 = ttk.LabelFrame(frame, text="10. Connectivity")
        lf10.pack(side="left", fill="both", expand=True, padx=10, pady=5)
        ttk.Label(lf10, text="Airport (km):").pack(anchor="w")
        ttk.Entry(lf10, textvariable=self.var_dist_airport).pack(anchor="w")
        ttk.Label(lf10, text="Railway (km):").pack(anchor="w")
        ttk.Entry(lf10, textvariable=self.var_dist_railway).pack(anchor="w")
        ttk.Label(lf10, text="Bus Stand (km):").pack(anchor="w")
        ttk.Entry(lf10, textvariable=self.var_dist_bus).pack(anchor="w")

    def create_section_suitable(self, parent):
        lf = ttk.LabelFrame(parent, text="11. Suitable For")
        lf.pack(fill="x", padx=10, pady=5)
        options = ["IT Company", "CA Firm", "Law Firm", "Startup", "Corporate Office"]
        self.create_checkbox_grid(lf, options, self.suitable_vars)

    def create_section_desc(self, parent):
        lf = ttk.LabelFrame(parent, text="12. Description")
        lf.pack(fill="x", padx=10, pady=5)
        self.txt_desc = tk.Text(lf, height=5, width=80)
        self.txt_desc.pack(padx=5, pady=5)

    def create_section_images(self, parent):
        lf = ttk.LabelFrame(parent, text="13. Images")
        lf.pack(fill="x", padx=10, pady=5)
        
        btn_frame = tk.Frame(lf)
        btn_frame.pack(fill="x")
        tk.Button(btn_frame, text="Upload Images", command=self.upload_images).pack(side="left")
        tk.Label(btn_frame, text="(JPG/PNG only, Max 5)").pack(side="left", padx=10)
        
        self.lst_images = tk.Listbox(lf, height=4)
        self.lst_images.pack(fill="x", padx=5, pady=5)

    def create_section_contact(self, parent):
        lf = ttk.LabelFrame(parent, text="14. Listed By")
        lf.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(lf, text="Name:").grid(row=0, column=0)
        ttk.Entry(lf, textvariable=self.var_contact_name).grid(row=0, column=1)
        
        ttk.Label(lf, text="Type:").grid(row=0, column=2)
        ttk.Combobox(lf, textvariable=self.var_contact_type, values=["Agent", "Owner", "Builder"]).grid(row=0, column=3)
        
        ttk.Label(lf, text="Contact (+91...):").grid(row=1, column=0)
        ttk.Entry(lf, textvariable=self.var_contact_phone).grid(row=1, column=1)
        
        ttk.Label(lf, text="Email:").grid(row=1, column=2)
        ttk.Entry(lf, textvariable=self.var_contact_email).grid(row=1, column=3)

    # --- HELPER LOGIC ---
    def create_checkbox_grid(self, parent, options, storage_dict):
        for i, opt in enumerate(options):
            var = tk.BooleanVar()
            storage_dict[opt] = var
            c = ttk.Checkbutton(parent, text=opt, variable=var)
            c.grid(row=i//3, column=i%3, sticky="w", padx=5)

    def generate_slug(self, *args):
        title = self.var_title.get()
        slug = title.lower().strip().replace(" ", "-")
        slug = re.sub(r'[^a-z0-9\-]', '', slug)
        self.var_slug.set(slug)

    def get_next_id(self):
        try:
            with open(JSON_FILE, 'r') as f:
                data = json.load(f)
            if not data:
                return "OFF001"
            
            max_id = 0
            for item in data:
                try:
                    curr_id = int(item['id'].replace("OFF", ""))
                    if curr_id > max_id:
                        max_id = curr_id
                except:
                    pass
            return f"OFF{max_id + 1:03d}"
        except Exception as e:
            return "OFF001"

    # --- SAFE VALUE GETTERS ---
    def get_clean_float(self, var):
        val = var.get()
        clean = re.sub(r'[^\d.]', '', val)
        try:
            return float(clean)
        except:
            return 0.0

    def get_clean_int(self, var):
        val = var.get()
        clean = re.sub(r'[^\d]', '', val)
        try:
            return int(clean)
        except:
            return 0

    def upload_images(self):
        files = filedialog.askopenfilenames(filetypes=[("Images", "*.jpg *.jpeg *.png")])
        
        current_count = self.lst_images.size()
        if current_count + len(files) > 5:
            messagebox.showerror("Error", "Maximum 5 images allowed.")
            return

        for f in files:
            ext = os.path.splitext(f)[1].lower()
            if ext not in ['.jpg', '.jpeg', '.png']:
                continue
            
            self.image_paths.append(f)
            self.lst_images.insert(tk.END, os.path.basename(f))

    # --- VALIDATION ---
    def validate_form(self):
        if not re.match(r"^OFF\d{3}$", self.var_id.get()):
            messagebox.showerror("Validation Error", "ID must be in format OFF###")
            return False

        required = [
            (self.var_title.get(), "Title"),
            (self.var_city.get(), "City"),
            (self.var_sector.get(), "Sector"),
            (self.var_contact_phone.get(), "Phone Number"),
        ]
        for val, name in required:
            if not val.strip():
                messagebox.showerror("Validation Error", f"{name} is required.")
                return False

        builtup = self.get_clean_float(self.var_builtup)
        carpet = self.get_clean_float(self.var_carpet)

        if carpet > builtup:
            messagebox.showerror("Validation Error", "Carpet area cannot exceed Built-up area.")
            return False
        
        if builtup <= 0:
            messagebox.showerror("Validation Error", "Built-up area must be > 0.")
            return False

        return True

    # --- ACTIONS ---
    def on_new(self):
        new_id = self.get_next_id()
        self.var_id.set(new_id)
        
        self.var_title.set("")
        self.var_slug.set("")
        self.var_builtup.set("0")
        self.var_carpet.set("0")
        self.var_rent.set("0")
        self.var_deposit.set("0")
        self.var_price_sqft.set("0")
        self.var_sector.set("")
        self.var_landmark.set("")
        self.var_pincode.set("")
        self.var_contact_name.set("")
        self.var_contact_phone.set("+91")
        self.var_contact_email.set("")
        self.var_floor_no.set("0")
        self.var_total_floors.set("0")
        self.var_parking_covered.set("0")
        self.var_parking_open.set("0")
        self.var_age.set("0")

        self.txt_desc.delete("1.0", tk.END)
        self.lst_images.delete(0, tk.END)
        self.image_paths = []
        self.created_at = datetime.now().isoformat()
        
        for v in self.features_vars.values(): v.set(False)
        for v in self.amenities_vars.values(): v.set(False)
        for v in self.suitable_vars.values(): v.set(False)

        if len(self.tree.selection()) > 0:
            self.tree.selection_remove(self.tree.selection()[0])

    def load_property(self, load_id):
        with open(JSON_FILE, 'r') as f:
            data = json.load(f)
        
        record = next((item for item in data if item["id"] == load_id), None)
        
        if not record:
            messagebox.showerror("Error", "Property ID not found")
            return
            
        self.var_id.set(record.get('id', ''))
        self.var_title.set(record.get('title', ''))
        self.var_slug.set(record.get('slug', ''))
        self.var_type.set(record.get('type', ''))
        self.var_subtype.set(record.get('sub_type', ''))
        self.var_status.set(record.get('status', ''))
        self.var_availability.set(record.get('availability', ''))
        
        loc = record.get('location', {})
        self.var_city.set(loc.get('city', ''))
        self.var_state.set(loc.get('state', ''))
        self.var_sector.set(loc.get('sector', ''))
        self.var_landmark.set(loc.get('landmark', ''))
        self.var_pincode.set(loc.get('pincode', ''))
        
        area = record.get('area', {})
        self.var_builtup.set(area.get('built_up', '0'))
        self.var_carpet.set(area.get('carpet', '0'))
        
        floor = record.get('floor', {})
        self.var_floor_no.set(floor.get('number', '0'))
        self.var_total_floors.set(floor.get('total', '0'))
        
        attr = record.get('attributes', {})
        self.var_furnishing.set(attr.get('furnishing', ''))
        self.var_facing.set(attr.get('facing', ''))
        self.var_age.set(attr.get('age', '0'))
        self.var_ownership.set(attr.get('ownership', ''))
        
        price = record.get('price', {})
        self.var_rent.set(price.get('rent', '0'))
        self.var_deposit.set(price.get('deposit', '0'))
        self.var_maintenance.set(price.get('maintenance', ''))
        self.var_price_sqft.set(price.get('sqft_price', '0'))
        
        parking = record.get('parking', {})
        self.var_parking_covered.set(parking.get('covered', '0'))
        self.var_parking_open.set(parking.get('open', '0'))
        
        conn = record.get('connectivity', {})
        self.var_dist_airport.set(conn.get('airport', ''))
        self.var_dist_railway.set(conn.get('railway', ''))
        self.var_dist_bus.set(conn.get('bus', ''))
        
        contact = record.get('contact', {})
        self.var_contact_name.set(contact.get('name', ''))
        self.var_contact_type.set(contact.get('type', ''))
        self.var_contact_phone.set(contact.get('phone', ''))
        self.var_contact_email.set(contact.get('email', ''))
        
        self.created_at = record.get('createdAt', datetime.now().isoformat())

        self.txt_desc.delete("1.0", tk.END)
        self.txt_desc.insert("1.0", record.get('description', ''))
        
        features = record.get('features', [])
        for k, v in self.features_vars.items(): v.set(k in features)
            
        amenities = record.get('amenities', [])
        for k, v in self.amenities_vars.items(): v.set(k in amenities)

        suitable = record.get('suitable_for', [])
        for k, v in self.suitable_vars.items(): v.set(k in suitable)

        self.lst_images.delete(0, tk.END)
        self.image_paths = []
        for img in record.get('images', []):
            self.lst_images.insert(tk.END, img)

    def save_property(self):
        if not self.validate_form():
            return

        property_id = self.var_id.get()
        
        final_images = []
        current_list_items = self.lst_images.get(0, tk.END)
        
        for i, item in enumerate(current_list_items):
            if os.path.isabs(item):
                filename = f"{property_id}_{i+1}{os.path.splitext(item)[1]}"
                dest_path = os.path.join(IMAGE_DIR, filename)
                shutil.copy(item, dest_path)
                final_images.append(filename)
            else:
                final_images.append(item)

        data_dict = {
            "id": property_id,
            "title": self.var_title.get(),
            "slug": self.var_slug.get(),
            "type": self.var_type.get(),
            "sub_type": self.var_subtype.get(),
            "status": self.var_status.get(),
            "availability": self.var_availability.get(),
            "location": {
                "city": self.var_city.get(),
                "state": self.var_state.get(),
                "sector": self.var_sector.get(),
                "landmark": self.var_landmark.get(),
                "pincode": self.var_pincode.get()
            },
            "area": {
                "built_up": self.get_clean_int(self.var_builtup),
                "carpet": self.get_clean_int(self.var_carpet)
            },
            "floor": {
                "number": self.get_clean_int(self.var_floor_no),
                "total": self.get_clean_int(self.var_total_floors)
            },
            "attributes": {
                "furnishing": self.var_furnishing.get(),
                "facing": self.var_facing.get(),
                "age": self.get_clean_int(self.var_age),
                "ownership": self.var_ownership.get()
            },
            "price": {
                "rent": self.get_clean_float(self.var_rent),
                "deposit": self.get_clean_float(self.var_deposit),
                "maintenance": self.var_maintenance.get(),
                "sqft_price": self.get_clean_float(self.var_price_sqft)
            },
            "features": [k for k, v in self.features_vars.items() if v.get()],
            "amenities": [k for k, v in self.amenities_vars.items() if v.get()],
            "parking": {
                "covered": self.get_clean_int(self.var_parking_covered),
                "open": self.get_clean_int(self.var_parking_open)
            },
            "connectivity": {
                "airport": self.var_dist_airport.get(),
                "railway": self.var_dist_railway.get(),
                "bus": self.var_dist_bus.get()
            },
            "suitable_for": [k for k, v in self.suitable_vars.items() if v.get()],
            "description": self.txt_desc.get("1.0", tk.END).strip(),
            "images": final_images,
            "contact": {
                "name": self.var_contact_name.get(),
                "type": self.var_contact_type.get(),
                "phone": self.var_contact_phone.get(),
                "email": self.var_contact_email.get()
            },
            "createdAt": self.created_at,
            "updatedAt": datetime.now().isoformat()
        }

        try:
            with open(JSON_FILE, 'r') as f:
                all_data = json.load(f)
        except:
            all_data = []

        all_data = [d for d in all_data if d['id'] != property_id]
        all_data.append(data_dict)
        all_data.sort(key=lambda x: x['id'])

        with open(JSON_FILE, 'w') as f:
            json.dump(all_data, f, indent=4)

        messagebox.showinfo("Success", f"Property {property_id} saved successfully!")
        self.refresh_dashboard()

    def delete_property(self):
        prop_id = self.var_id.get()
        if not prop_id: return

        confirm = messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete {prop_id}?")
        if confirm:
            with open(JSON_FILE, 'r') as f:
                data = json.load(f)
            
            new_data = [d for d in data if d['id'] != prop_id]
            
            with open(JSON_FILE, 'w') as f:
                json.dump(new_data, f, indent=4)
            
            messagebox.showinfo("Deleted", "Property deleted.")
            self.on_new()
            self.refresh_dashboard()

if __name__ == "__main__":
    root = tk.Tk()
    app = OfficePropertyManager(root)
    root.mainloop()