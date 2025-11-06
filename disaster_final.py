import os
import shutil
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import ttkbootstrap as tb
from ttkbootstrap.constants import *
from PIL import Image, ImageDraw, ImageFont, ImageTk
import mysql.connector
from mysql.connector import Error
import matplotlib
matplotlib.use("Agg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import pandas as pd

# PDF export optional
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas as pdfcanvas
    REPORTLAB_AVAILABLE = True
except Exception:
    REPORTLAB_AVAILABLE = False

BASE_DIR = os.path.dirname(__file__)
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)

def create_placeholder(path, size=(800,200), text="PLACEHOLDER"):
    if os.path.exists(path):
        return
    img = Image.new("RGB", size, (245,245,245))
    draw = ImageDraw.Draw(img)
    try:
        fnt = ImageFont.truetype("DejaVuSans.ttf", 28)
    except Exception:
        fnt = ImageFont.load_default()
    w,h = draw.textsize(text, font=fnt)
    draw.text(((size[0]-w)//2, (size[1]-h)//2), text, fill=(140,140,140), font=fnt)
    img.save(path)

# default placeholders (use any extension, we will detect actual files later)
create_placeholder(os.path.join(ASSETS_DIR, "banner.png"), size=(1200,220), text="Disaster Relief Dashboard")
create_placeholder(os.path.join(ASSETS_DIR, "logo.jpg"), size=(180,180), text="LOGO")
create_placeholder(os.path.join(ASSETS_DIR, "card_placeholder.jpeg"), size=(400,200), text="Image")


class ModernApp:
    def __init__(self, root):
        # theme - using dark theme with colorful accents
        self.style = tb.Style(theme="superhero")
        self.root = root
        self.root.title("Disaster Relief Management System — Modern")
        self.root.geometry("1400x900")
        self.root.minsize(1200,750)
        
        # Custom color scheme for dark theme with vibrant colors
        self.colors = {
            'primary': '#3B82F6',      # Blue
            'secondary': '#6366F1',     # Indigo
            'accent': '#8B5CF6',       # Purple
            'success': '#10B981',      # Green
            'warning': '#F59E0B',      # Amber
            'danger': '#EF4444',       # Red
            'info': '#06B6D4',        # Cyan
            'pink': '#EC4899',        # Pink
            'orange': '#F97316',       # Orange
            'teal': '#14B8A6',        # Teal
            'sidebar_bg': '#1E293B',   # Dark slate
            'card_bg': '#0F172A',      # Darker slate
            'text_primary': '#F1F5F9', # Light text
            'text_secondary': '#CBD5E1' # Lighter gray
        }

        # DB / Auth
        self.conn = None
        self.cursor = None
        self.current_user = None

        # layout
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=1)

        # sidebar + content with enhanced styling
        self.sidebar = ttk.Frame(self.root, width=280, bootstyle="dark")
        self.sidebar.grid(row=0, column=0, sticky="ns")
        self.sidebar.grid_propagate(False)

        self.content = ttk.Frame(self.root, padding=(20,20))
        self.content.grid(row=0, column=1, sticky="nsew")

        # build UI
        self._build_sidebar()
        self._build_landing()
        self._build_dashboard()

        # initial state
        self.show_landing()

    # ---------------------
    # helpers for asset paths (auto-detect extension)
    # ---------------------
    def _detect_asset(self, base_name):
        for ext in [".png", ".jpg", ".jpeg"]:
            p = os.path.join(ASSETS_DIR, base_name + ext)
            if os.path.exists(p):
                return p
        # fallback to what placeholder created (png/jpg)
        fallback = os.path.join(ASSETS_DIR, base_name + ".png")
        if os.path.exists(fallback):
            return fallback
        # last resort: return base path even if missing (PIL will throw)
        return os.path.join(ASSETS_DIR, base_name + ".png")

    # ---------------------
    # Sidebar
    # ---------------------
    def _build_sidebar(self):
        # clear (for rebuilds)
        for w in self.sidebar.winfo_children():
            w.destroy()

        logo_path = self._detect_asset("logo")
        try:
            logo_img = Image.open(logo_path).resize((110,110), Image.LANCZOS)
        except Exception:
            create_placeholder(logo_path, (110,110), "LOGO")
            logo_img = Image.open(logo_path).resize((110,110), Image.LANCZOS)
        self.logo_tk = ImageTk.PhotoImage(logo_img)

        logo_frame = ttk.Frame(self.sidebar, padding=20)
        logo_frame.pack(fill='x', pady=(15,10))
        logo_img_label = ttk.Label(logo_frame, image=self.logo_tk)
        logo_img_label.pack()
        logo_img_label.image = self.logo_tk
        ttk.Label(logo_frame, text="Disaster Relief", font=("Segoe UI", 16, "bold"), foreground="#FFFFFF").pack(pady=(8,2))
        ttk.Label(logo_frame, text="Admin Dashboard", font=("Segoe UI", 10), foreground="#BDC3C7").pack()

        ttk.Separator(self.sidebar, orient='horizontal', bootstyle="light").pack(fill='x', padx=15, pady=10)

        self.nav_frame = ttk.Frame(self.sidebar, padding=(10,15))
        self.nav_frame.pack(fill='both', expand=True)

        # Navigation items with colorful styles
        nav_items = [
            ("📊 Dashboard", self.show_dashboard_home, "primary"),      # Blue
            ("📋 View Tables", self.show_view_tables, "info"),         # Cyan
            ("➕ Insert Records", self.show_insert, "success"),         # Green
            ("✏️ Update Records", self.show_update, "warning"),        # Amber
            ("🗑️ Delete Records", self.show_delete, "danger"),        # Red
            ("📈 Aggregate Operations", self.show_aggregate_ops, "secondary"),  # Indigo
            ("📄 Reports", self.show_reports, "primary"),             # Blue
            ("🖼️ Assets", self.show_assets, "info"),                  # Cyan
            ("👥 User Management", self.show_user_mgmt, "success"),  # Green
            ("🔌 Disconnect", self.disconnect_db, "danger")          # Red
        ]

        self.nav_buttons = {}
        for (label, cmd, style) in nav_items:
            b = ttk.Button(self.nav_frame, text=label, command=cmd, bootstyle=style, width=26)
            b.pack(pady=5, padx=10)
            self.nav_buttons[label] = b

        ttk.Separator(self.sidebar, orient='horizontal', bootstyle="light").pack(fill='x', padx=15, pady=10)
        
        footer = ttk.Frame(self.sidebar, padding=15)
        footer.pack(fill='x')
        ttk.Label(footer, text="v2.0 • Premium UI", font=("Segoe UI", 9), foreground="#95A5A6").pack()

    # ---------------------
    # Landing (sign in & connect)
    # ---------------------
    def _build_landing(self):
        # clean landing if rebuilt
        for w in getattr(self, "landing_frame", []).winfo_children() if hasattr(self, "landing_frame") else []:
            pass

        self.landing_frame = ttk.Frame(self.content)
        self.landing_frame.place(relx=0, rely=0, relwidth=1, relheight=1)

        banner_path = self._detect_asset("banner")
        try:
            banner_img = Image.open(banner_path).resize((1200,200), Image.LANCZOS)
        except Exception:
            create_placeholder(banner_path, (1200,200), "DISASTER RELIEF")
            banner_img = Image.open(banner_path).resize((1200,200), Image.LANCZOS)
        self.banner_tk = ImageTk.PhotoImage(banner_img)
        banner_container = ttk.Frame(self.landing_frame)
        banner_container.pack(pady=(20,30))
        ttk.Label(banner_container, image=self.banner_tk).pack()
        ttk.Label(banner_container, image=self.banner_tk).image = self.banner_tk

        card = ttk.Frame(self.landing_frame, padding=40, relief="flat", bootstyle="light")
        card.pack(ipadx=20, ipady=20)

        ttk.Label(card, text="🔐 Sign in & Connect", font=("Segoe UI", 20, "bold"), foreground="#F1F5F9").grid(row=0, column=0, columnspan=2, pady=(0,8))
        ttk.Label(card, text="Sign in to your admin account then connect to MySQL", font=("Segoe UI", 10), foreground="#CBD5E1").grid(row=1, column=0, columnspan=2, pady=(0,20))

        ttk.Label(card, text="Admin Username:", font=("Segoe UI", 11), foreground="#CBD5E1").grid(row=2, column=0, sticky="e", pady=12, padx=(8,12))
        self.login_user = ttk.Entry(card, width=35, font=("Segoe UI", 10))
        self.login_user.grid(row=2, column=1, sticky="w", pady=12, padx=(4,8))

        ttk.Label(card, text="Admin Password:", font=("Segoe UI", 11), foreground="#CBD5E1").grid(row=3, column=0, sticky="e", pady=12, padx=(8,12))
        self.login_pass = ttk.Entry(card, width=35, show="*", font=("Segoe UI", 10))
        self.login_pass.grid(row=3, column=1, sticky="w", pady=12, padx=(4,8))

        ttk.Separator(card, orient='horizontal', bootstyle="secondary").grid(row=4, column=0, columnspan=2, sticky='ew', pady=20)

        ttk.Label(card, text="Host:", font=("Segoe UI", 11), foreground="#CBD5E1").grid(row=5, column=0, sticky="e", pady=12, padx=(8,12))
        self.host_entry = ttk.Entry(card, width=35, font=("Segoe UI", 10))
        self.host_entry.insert(0, "localhost")
        self.host_entry.grid(row=5, column=1, sticky="w", pady=12, padx=(4,8))

        ttk.Label(card, text="DB User:", font=("Segoe UI", 11), foreground="#CBD5E1").grid(row=6, column=0, sticky="e", pady=12, padx=(8,12))
        self.db_user_entry = ttk.Entry(card, width=35, font=("Segoe UI", 10))
        self.db_user_entry.insert(0, "root")
        self.db_user_entry.grid(row=6, column=1, sticky="w", pady=12, padx=(4,8))

        ttk.Label(card, text="DB Password:", font=("Segoe UI", 11), foreground="#CBD5E1").grid(row=7, column=0, sticky="e", pady=12, padx=(8,12))
        self.db_pass_entry = ttk.Entry(card, width=35, show="*", font=("Segoe UI", 10))
        self.db_pass_entry.grid(row=7, column=1, sticky="w", pady=12, padx=(4,8))

        ttk.Label(card, text="Database:", font=("Segoe UI", 11), foreground="#CBD5E1").grid(row=8, column=0, sticky="e", pady=12, padx=(8,12))
        self.db_entry = ttk.Entry(card, width=35, font=("Segoe UI", 10))
        self.db_entry.insert(0, "disaster_relief")
        self.db_entry.grid(row=8, column=1, sticky="w", pady=12, padx=(4,8))

        action_frame = ttk.Frame(card)
        action_frame.grid(row=9, column=0, columnspan=2, pady=(20,0))
        ttk.Button(action_frame, text="✨ Sign In & Connect", bootstyle="success", command=self.signin_and_connect, width=18).pack(side='left', padx=8)
        ttk.Button(action_frame, text="➕ Create Admin", bootstyle="info-outline", command=self.create_local_admin_prompt, width=18).pack(side='left', padx=8)

        self.conn_status_label = ttk.Label(card, text="Status: Not connected", font=("Segoe UI", 10, "bold"), foreground="#E74C3C")
        self.conn_status_label.grid(row=10, column=0, columnspan=2, pady=(15,0))

    # ---------------------
    # Dashboard & pages
    # ---------------------
    def _build_dashboard(self):
        # header with enhanced styling for dark theme and quick actions
        header = ttk.Frame(self.content, padding=(20,15))
        header.place(relx=0, rely=0, relwidth=1, height=90)
        
        # Left side - Title and breadcrumb
        left_header = ttk.Frame(header)
        left_header.pack(side="left", fill='y', padx=15)
        self.header_label = ttk.Label(left_header, text="Welcome — connect to start", font=("Segoe UI", 18, "bold"), foreground="#F1F5F9")
        self.header_label.pack(anchor='w')
        self.breadcrumb_label = ttk.Label(left_header, text="Dashboard", font=("Segoe UI", 9), foreground="#94A3B8")
        self.breadcrumb_label.pack(anchor='w', pady=(2,0))
        
        # Right side - Quick actions and user info
        right_header = ttk.Frame(header)
        right_header.pack(side="right", padx=15)
        
        # Quick action buttons
        quick_actions = ttk.Frame(right_header)
        quick_actions.pack(side='right', padx=(0,15))
        ttk.Button(quick_actions, text="🔍 Search", bootstyle="info-outline", command=self.show_search, width=10).pack(side='left', padx=3)
        ttk.Button(quick_actions, text="⚙️ Settings", bootstyle="secondary-outline", command=self.show_settings, width=10).pack(side='left', padx=3)
        ttk.Button(quick_actions, text="💾 Backup", bootstyle="success-outline", command=self.backup_database, width=10).pack(side='left', padx=3)
        
        self.user_label = ttk.Label(right_header, text="Not signed in", font=("Segoe UI", 11), foreground="#CBD5E1")
        self.user_label.pack(side='right')
        
        ttk.Separator(header, orient='horizontal', bootstyle="secondary").place(relx=0, rely=1, relwidth=1, height=2)

        self.pages = {}

        # home page with enhanced cards and statistics
        home_frame = ttk.Frame(self.content, padding=20)
        self.pages['home'] = home_frame
        
        # Statistics row
        stats_row = ttk.Frame(home_frame); stats_row.pack(fill='x', pady=(10,20))
        
        def make_stat_card(parent, title, value, icon, color_style):
            card = ttk.Frame(parent, padding=20, relief="flat", bootstyle="light")
            card.pack(side='left', expand=True, fill='both', padx=8)
            top_frame = ttk.Frame(card); top_frame.pack(fill='x')
            ttk.Label(top_frame, text=icon, font=("Segoe UI", 28)).pack(side='left', padx=(0,12))
            text_frame = ttk.Frame(top_frame); text_frame.pack(side='left', fill='both', expand=True)
            ttk.Label(text_frame, text=title, font=("Segoe UI", 11), foreground="#CBD5E1").pack(anchor='w')
            value_label = ttk.Label(text_frame, text=str(value), font=("Segoe UI", 24, "bold"), foreground="#F1F5F9")
            value_label.pack(anchor='w', pady=(4,0))
            value_label.config(textvariable=value) if hasattr(value, '__class__') else None
            return card, value_label
        
        self.stat_cards = {}
        self.stat_camp_label = ttk.Label(stats_row, text="0", font=("Segoe UI", 24, "bold"), foreground="#3B82F6")
        self.stat_volunteer_label = ttk.Label(stats_row, text="0", font=("Segoe UI", 24, "bold"), foreground="#10B981")
        self.stat_victim_label = ttk.Label(stats_row, text="0", font=("Segoe UI", 24, "bold"), foreground="#F59E0B")
        self.stat_donation_label = ttk.Label(stats_row, text="0", font=("Segoe UI", 24, "bold"), foreground="#EF4444")
        
        # Create stat cards
        camp_frame = ttk.Frame(stats_row, padding=20, relief="flat", bootstyle="light"); camp_frame.pack(side='left', expand=True, fill='both', padx=8)
        ttk.Label(camp_frame, text="🏕️", font=("Segoe UI", 28)).pack(anchor='w')
        ttk.Label(camp_frame, text="Total Camps", font=("Segoe UI", 11), foreground="#CBD5E1").pack(anchor='w', pady=(8,0))
        self.stat_camp_label = ttk.Label(camp_frame, text="0", font=("Segoe UI", 24, "bold"), foreground="#3B82F6")
        self.stat_camp_label.pack(anchor='w', pady=(4,0))
        
        vol_frame = ttk.Frame(stats_row, padding=20, relief="flat", bootstyle="light"); vol_frame.pack(side='left', expand=True, fill='both', padx=8)
        ttk.Label(vol_frame, text="👥", font=("Segoe UI", 28)).pack(anchor='w')
        ttk.Label(vol_frame, text="Volunteers", font=("Segoe UI", 11), foreground="#CBD5E1").pack(anchor='w', pady=(8,0))
        self.stat_volunteer_label = ttk.Label(vol_frame, text="0", font=("Segoe UI", 24, "bold"), foreground="#10B981")
        self.stat_volunteer_label.pack(anchor='w', pady=(4,0))
        
        victim_frame = ttk.Frame(stats_row, padding=20, relief="flat", bootstyle="light"); victim_frame.pack(side='left', expand=True, fill='both', padx=8)
        ttk.Label(victim_frame, text="🏠", font=("Segoe UI", 28)).pack(anchor='w')
        ttk.Label(victim_frame, text="Victims", font=("Segoe UI", 11), foreground="#CBD5E1").pack(anchor='w', pady=(8,0))
        self.stat_victim_label = ttk.Label(victim_frame, text="0", font=("Segoe UI", 24, "bold"), foreground="#F59E0B")
        self.stat_victim_label.pack(anchor='w', pady=(4,0))
        
        donation_frame = ttk.Frame(stats_row, padding=20, relief="flat", bootstyle="light"); donation_frame.pack(side='left', expand=True, fill='both', padx=8)
        ttk.Label(donation_frame, text="💰", font=("Segoe UI", 28)).pack(anchor='w')
        ttk.Label(donation_frame, text="Donations", font=("Segoe UI", 11), foreground="#CBD5E1").pack(anchor='w', pady=(8,0))
        self.stat_donation_label = ttk.Label(donation_frame, text="0", font=("Segoe UI", 24, "bold"), foreground="#EF4444")
        self.stat_donation_label.pack(anchor='w', pady=(4,0))
        
        card_row = ttk.Frame(home_frame); card_row.pack(fill='x', pady=(0,20))

        def make_card(parent, title, subtitle, image_path=None, icon="📊"):
            card = ttk.Frame(parent, padding=20, relief="flat", bootstyle="light")
            header_frame = ttk.Frame(card); header_frame.pack(fill='x', pady=(0,10))
            ttk.Label(header_frame, text=icon, font=("Segoe UI", 24)).pack(side='left', padx=(0,10))
            title_frame = ttk.Frame(header_frame); title_frame.pack(side='left', fill='both', expand=True)
            ttk.Label(title_frame, text=title, font=("Segoe UI", 14, "bold"), foreground="#F1F5F9").pack(anchor='w')
            ttk.Label(title_frame, text=subtitle, font=("Segoe UI", 10), foreground="#CBD5E1").pack(anchor='w', pady=(2,0))
            if image_path and os.path.exists(image_path):
                img = Image.open(image_path).resize((280,140), Image.LANCZOS)
                tkimg = ImageTk.PhotoImage(img)
                lbl = ttk.Label(card, image=tkimg)
                lbl.image = tkimg
                lbl.pack(pady=(10,0))
            return card

        left_cards = ttk.Frame(card_row); left_cards.pack(side='left', expand=True, fill='both', padx=10)
        make_card(left_cards, "Quick Actions", "Common operations at your fingertips", None, "⚡").pack(fill='x', pady=8)
        make_card(left_cards, "Recent Activity", "Track your latest changes", None, "📊").pack(fill='x', pady=8)

        right_cards = ttk.Frame(card_row, width=450); right_cards.pack(side='right', padx=10)
        chart_card = make_card(right_cards, "System Health", "Database connection status", None, "💚"); chart_card.pack(fill='both', expand=True)

        table_area = ttk.Frame(home_frame); table_area.pack(fill='both', expand=True, pady=(10,0))
        ttk.Label(table_area, text="📋 Quick Table: Victim (preview)", font=("Segoe UI", 13, "bold"), foreground="#F1F5F9").pack(anchor='w', pady=(0,10))
        self.quick_tree = ttk.Treeview(table_area, columns=("id","name","city","camp"), show="headings", bootstyle="primary")
        for c,h in [("id","ID"),("name","Name"),("city","City"),("camp","Camp")]:
            self.quick_tree.heading(c, text=h); self.quick_tree.column(c, width=150)
        self.quick_tree.pack(fill='both', expand=True)

        # view tables with enhanced styling
        view_frame = ttk.Frame(self.content, padding=20); self.pages['view'] = view_frame
        ttk.Label(view_frame, text="📋 View Tables", font=("Segoe UI", 18, "bold"), foreground="#F1F5F9").pack(anchor='w', pady=(0,15))
        top = ttk.Frame(view_frame); top.pack(fill='x', pady=10)
        ttk.Label(top, text="Select Table:", font=("Segoe UI", 11)).pack(side='left', padx=8)
        tables = ['victim','relief_camp','volunteer','donor','donation','supply','admin_alerts','admins','medical_history','victim_assignment']
        self.table_combo = ttk.Combobox(top, values=tables, state='readonly', width=25, font=("Segoe UI", 10))
        self.table_combo.set('victim'); self.table_combo.pack(side='left', padx=8)
        ttk.Button(top, text="🔍 Load", bootstyle="primary", command=self.load_table_data, width=12).pack(side='left', padx=8)
        ttk.Button(top, text="🔄 Refresh", bootstyle="secondary", command=self.load_table_data, width=12).pack(side='left', padx=8)
        
        # Search bar
        search_frame = ttk.Frame(view_frame); search_frame.pack(fill='x', pady=(10,0))
        ttk.Label(search_frame, text="🔎 Search:", font=("Segoe UI", 11), foreground="#CBD5E1").pack(side='left', padx=8)
        self.table_search_entry = ttk.Entry(search_frame, width=40, font=("Segoe UI", 10))
        self.table_search_entry.pack(side='left', padx=8, fill='x', expand=True)
        self.table_search_entry.bind('<KeyRelease>', self.filter_table_data)
        ttk.Button(search_frame, text="Clear", bootstyle="secondary-outline", command=self.clear_search, width=10).pack(side='left', padx=8)
        self.table_data_cache = []  # Store original data for filtering
        
        table_frame = ttk.Frame(view_frame); table_frame.pack(fill='both', expand=True, pady=(15,0))
        self.main_tree = ttk.Treeview(table_frame, show='headings', bootstyle="primary")
        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.main_tree.yview, bootstyle="primary-round")
        hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=self.main_tree.xview, bootstyle="primary-round")
        self.main_tree.configure(yscroll=vsb.set, xscroll=hsb.set)
        vsb.pack(side='right', fill='y'); hsb.pack(side='bottom', fill='x'); self.main_tree.pack(fill='both', expand=True)

        # insert - Enhanced with all tables
        insert_frame = ttk.Frame(self.content, padding=20); self.pages['insert'] = insert_frame
        ttk.Label(insert_frame, text="➕ Insert Records - All Tables", font=("Segoe UI", 18, "bold"), foreground="#F1F5F9").pack(anchor='w', pady=(0,15))
        ins_notebook = ttk.Notebook(insert_frame); ins_notebook.pack(fill='both', expand=True, pady=(10,0))
        
        # Victim tab with enhanced styling
        frm_victim = ttk.Frame(ins_notebook, padding=25); ins_notebook.add(frm_victim, text="👤 Victim")
        ttk.Label(frm_victim, text="Name*", font=("Segoe UI", 11), foreground="#CBD5E1").grid(row=0,column=0,sticky='e', padx=15, pady=10)
        self.i_v_name = ttk.Entry(frm_victim, width=35, font=("Segoe UI", 10)); self.i_v_name.grid(row=0,column=1, pady=10, sticky='w')
        ttk.Label(frm_victim, text="Age", font=("Segoe UI", 11), foreground="#CBD5E1").grid(row=1,column=0,sticky='e', padx=15, pady=10)
        self.i_v_age = ttk.Entry(frm_victim, width=15, font=("Segoe UI", 10)); self.i_v_age.grid(row=1,column=1, pady=10, sticky='w')
        ttk.Label(frm_victim, text="City", font=("Segoe UI", 11), foreground="#CBD5E1").grid(row=2,column=0,sticky='e', padx=15, pady=10)
        self.i_v_city = ttk.Entry(frm_victim, width=25, font=("Segoe UI", 10)); self.i_v_city.grid(row=2,column=1, pady=10, sticky='w')
        ttk.Label(frm_victim, text="State", font=("Segoe UI", 11), foreground="#CBD5E1").grid(row=3,column=0,sticky='e', padx=15, pady=10)
        self.i_v_state = ttk.Entry(frm_victim, width=25, font=("Segoe UI", 10)); self.i_v_state.grid(row=3,column=1, pady=10, sticky='w')
        ttk.Label(frm_victim, text="Contact", font=("Segoe UI", 11), foreground="#CBD5E1").grid(row=4,column=0,sticky='e', padx=15, pady=10)
        self.i_v_contact = ttk.Entry(frm_victim, width=25, font=("Segoe UI", 10)); self.i_v_contact.grid(row=4,column=1, pady=10, sticky='w')
        ttk.Label(frm_victim, text="Camp ID", font=("Segoe UI", 11), foreground="#CBD5E1").grid(row=5,column=0,sticky='e', padx=15, pady=10)
        self.i_v_camp = ttk.Entry(frm_victim, width=15, font=("Segoe UI", 10)); self.i_v_camp.grid(row=5,column=1, pady=10, sticky='w')
        ttk.Button(frm_victim, text="✅ Add Victim", bootstyle="success", command=self.insert_victim, width=20).grid(row=6,column=0,columnspan=2, pady=20)

        # Relief Camp tab with enhanced styling
        frm_camp = ttk.Frame(ins_notebook, padding=25); ins_notebook.add(frm_camp, text="🏕️ Relief Camp")
        ttk.Label(frm_camp, text="Camp Name*", font=("Segoe UI", 11), foreground="#CBD5E1").grid(row=0,column=0,sticky='e', padx=15, pady=10)
        self.i_c_name = ttk.Entry(frm_camp, width=35, font=("Segoe UI", 10)); self.i_c_name.grid(row=0,column=1, pady=10, sticky='w')
        ttk.Label(frm_camp, text="Location*", font=("Segoe UI", 11), foreground="#CBD5E1").grid(row=1,column=0,sticky='e', padx=15, pady=10)
        self.i_c_location = ttk.Entry(frm_camp, width=35, font=("Segoe UI", 10)); self.i_c_location.grid(row=1,column=1, pady=10, sticky='w')
        ttk.Label(frm_camp, text="Capacity*", font=("Segoe UI", 11), foreground="#CBD5E1").grid(row=2,column=0,sticky='e', padx=15, pady=10)
        self.i_c_capacity = ttk.Entry(frm_camp, width=15, font=("Segoe UI", 10)); self.i_c_capacity.grid(row=2,column=1, pady=10, sticky='w')
        ttk.Label(frm_camp, text="Contact", font=("Segoe UI", 11), foreground="#CBD5E1").grid(row=3,column=0,sticky='e', padx=15, pady=10)
        self.i_c_contact = ttk.Entry(frm_camp, width=25, font=("Segoe UI", 10)); self.i_c_contact.grid(row=3,column=1, pady=10, sticky='w')
        ttk.Button(frm_camp, text="✅ Add Relief Camp", bootstyle="success", command=self.insert_relief_camp, width=20).grid(row=4,column=0,columnspan=2, pady=20)

        # Volunteer tab
        frm_volunteer = ttk.Frame(ins_notebook, padding=12); ins_notebook.add(frm_volunteer, text="Volunteer")
        ttk.Label(frm_volunteer, text="Name*").grid(row=0,column=0,sticky='e', padx=6, pady=6)
        self.i_vol_name = ttk.Entry(frm_volunteer, width=30); self.i_vol_name.grid(row=0,column=1, pady=6)
        ttk.Label(frm_volunteer, text="Skills").grid(row=1,column=0,sticky='e', padx=6, pady=6)
        self.i_vol_skills = ttk.Entry(frm_volunteer, width=30); self.i_vol_skills.grid(row=1,column=1, pady=6)
        ttk.Label(frm_volunteer, text="Phone").grid(row=2,column=0,sticky='e', padx=6, pady=6)
        self.i_vol_phone = ttk.Entry(frm_volunteer, width=20); self.i_vol_phone.grid(row=2,column=1, pady=6, sticky='w')
        ttk.Label(frm_volunteer, text="Camp ID").grid(row=3,column=0,sticky='e', padx=6, pady=6)
        self.i_vol_camp = ttk.Entry(frm_volunteer, width=10); self.i_vol_camp.grid(row=3,column=1, pady=6, sticky='w')
        ttk.Label(frm_volunteer, text="Supervisor ID").grid(row=4,column=0,sticky='e', padx=6, pady=6)
        self.i_vol_supervisor = ttk.Entry(frm_volunteer, width=10); self.i_vol_supervisor.grid(row=4,column=1, pady=6, sticky='w')
        ttk.Label(frm_volunteer, text="Availability").grid(row=5,column=0,sticky='e', padx=6, pady=6)
        self.i_vol_availability = ttk.Combobox(frm_volunteer, values=['full-time','part-time','on-call','unavailable'], state='readonly', width=15)
        self.i_vol_availability.set('on-call'); self.i_vol_availability.grid(row=5,column=1, pady=6, sticky='w')
        ttk.Label(frm_volunteer, text="Role").grid(row=6,column=0,sticky='e', padx=6, pady=6)
        self.i_vol_role = ttk.Entry(frm_volunteer, width=20); self.i_vol_role.grid(row=6,column=1, pady=6, sticky='w')
        ttk.Button(frm_volunteer, text="Add Volunteer", bootstyle="success-outline", command=self.insert_volunteer).grid(row=7,column=0,columnspan=2, pady=12)

        # Donor tab - FIXED
        frm_donor = ttk.Frame(ins_notebook, padding=12); ins_notebook.add(frm_donor, text="Donor")
        ttk.Label(frm_donor, text="Donor Name*").grid(row=0,column=0,sticky='e', padx=6, pady=6)
        self.i_donor_name = ttk.Entry(frm_donor, width=30); self.i_donor_name.grid(row=0,column=1, pady=6)
        ttk.Label(frm_donor, text="Contact").grid(row=1,column=0,sticky='e', padx=6, pady=6)
        self.i_donor_contact = ttk.Entry(frm_donor, width=20); self.i_donor_contact.grid(row=1,column=1, pady=6, sticky='w')
        ttk.Label(frm_donor, text="Email").grid(row=2,column=0,sticky='e', padx=6, pady=6)
        self.i_donor_email = ttk.Entry(frm_donor, width=30); self.i_donor_email.grid(row=2,column=1, pady=6)
        ttk.Label(frm_donor, text="Address").grid(row=3,column=0,sticky='e', padx=6, pady=6)
        self.i_donor_address = ttk.Entry(frm_donor, width=30); self.i_donor_address.grid(row=3,column=1, pady=6)
        ttk.Button(frm_donor, text="Add Donor", bootstyle="success-outline", command=self.insert_donor).grid(row=4,column=0,columnspan=2, pady=12)

        # Donation tab - FIXED
        frm_donation = ttk.Frame(ins_notebook, padding=12); ins_notebook.add(frm_donation, text="Donation")
        ttk.Label(frm_donation, text="Donor ID*").grid(row=0,column=0,sticky='e', padx=6, pady=6)
        self.i_donation_donor = ttk.Entry(frm_donation, width=10); self.i_donation_donor.grid(row=0,column=1, pady=6, sticky='w')
        ttk.Label(frm_donation, text="Amount*").grid(row=1,column=0,sticky='e', padx=6, pady=6)
        self.i_donation_amount = ttk.Entry(frm_donation, width=15); self.i_donation_amount.grid(row=1,column=1, pady=6, sticky='w')
        ttk.Label(frm_donation, text="Donation Type").grid(row=2,column=0,sticky='e', padx=6, pady=6)
        self.i_donation_type = ttk.Combobox(frm_donation, values=['cash','goods','services'], state='readonly', width=12)
        self.i_donation_type.set('cash'); self.i_donation_type.grid(row=2,column=1, pady=6, sticky='w')
        ttk.Label(frm_donation, text="Description").grid(row=3,column=0,sticky='e', padx=6, pady=6)
        self.i_donation_desc = ttk.Entry(frm_donation, width=30); self.i_donation_desc.grid(row=3,column=1, pady=6)
        ttk.Label(frm_donation, text="Allocated Camp ID").grid(row=4,column=0,sticky='e', padx=6, pady=6)
        self.i_donation_camp = ttk.Entry(frm_donation, width=10); self.i_donation_camp.grid(row=4,column=1, pady=6, sticky='w')
        ttk.Button(frm_donation, text="Add Donation", bootstyle="success-outline", command=self.insert_donation).grid(row=5,column=0,columnspan=2, pady=12)

        # Supply tab - FIXED (using grid consistently)
        frm_supply = ttk.Frame(ins_notebook, padding=12); ins_notebook.add(frm_supply, text="Supply")
        ttk.Label(frm_supply, text="Item Name*").grid(row=0,column=0,sticky='e', padx=6, pady=6)
        self.i_supply_item = ttk.Entry(frm_supply, width=30); self.i_supply_item.grid(row=0,column=1, pady=6)
        ttk.Label(frm_supply, text="Quantity").grid(row=1,column=0,sticky='e', padx=6, pady=6)
        self.i_supply_qty = ttk.Entry(frm_supply, width=10); self.i_supply_qty.grid(row=1,column=1, pady=6, sticky='w')
        ttk.Label(frm_supply, text="Unit").grid(row=2,column=0,sticky='e', padx=6, pady=6)
        self.i_supply_unit = ttk.Entry(frm_supply, width=10); self.i_supply_unit.insert(0, "unit"); self.i_supply_unit.grid(row=2,column=1, pady=6, sticky='w')
        ttk.Label(frm_supply, text="Camp ID").grid(row=3,column=0,sticky='e', padx=6, pady=6)
        self.i_supply_camp = ttk.Entry(frm_supply, width=10); self.i_supply_camp.grid(row=3,column=1, pady=6, sticky='w')
        ttk.Button(frm_supply, text="Add Supply", bootstyle="success-outline", command=self.insert_supply).grid(row=4,column=0,columnspan=2, pady=12)

        # Medical History tab - FIXED (using grid consistently)
        frm_medical = ttk.Frame(ins_notebook, padding=12); ins_notebook.add(frm_medical, text="Medical History")
        ttk.Label(frm_medical, text="Victim ID*").grid(row=0,column=0,sticky='e', padx=6, pady=6)
        self.i_med_victim = ttk.Entry(frm_medical, width=10); self.i_med_victim.grid(row=0,column=1, pady=6, sticky='w')
        ttk.Label(frm_medical, text="Condition Number*").grid(row=1,column=0,sticky='e', padx=6, pady=6)
        self.i_med_cond_num = ttk.Entry(frm_medical, width=10); self.i_med_cond_num.grid(row=1,column=1, pady=6, sticky='w')
        ttk.Label(frm_medical, text="Condition Name*").grid(row=2,column=0,sticky='e', padx=6, pady=6)
        self.i_med_cond_name = ttk.Entry(frm_medical, width=30); self.i_med_cond_name.grid(row=2,column=1, pady=6)
        ttk.Label(frm_medical, text="Date of Diagnosis").grid(row=3,column=0,sticky='e', padx=6, pady=6)
        self.i_med_diagnosis_date = ttk.Entry(frm_medical, width=15); self.i_med_diagnosis_date.grid(row=3,column=1, pady=6, sticky='w')
        ttk.Label(frm_medical, text="Notes").grid(row=4,column=0,sticky='e', padx=6, pady=6)
        self.i_med_notes = ttk.Entry(frm_medical, width=30); self.i_med_notes.grid(row=4,column=1, pady=6)
        ttk.Button(frm_medical, text="Add Medical Record", bootstyle="success-outline", command=self.insert_medical_history).grid(row=5,column=0,columnspan=2, pady=12)

        # Victim Assignment tab - FIXED (using grid consistently)
        frm_assignment = ttk.Frame(ins_notebook, padding=12); ins_notebook.add(frm_assignment, text="Victim Assignment")
        ttk.Label(frm_assignment, text="Victim ID*").grid(row=0,column=0,sticky='e', padx=6, pady=6)
        self.i_assign_victim = ttk.Entry(frm_assignment, width=10); self.i_assign_victim.grid(row=0,column=1, pady=6, sticky='w')
        ttk.Label(frm_assignment, text="Volunteer ID").grid(row=1,column=0,sticky='e', padx=6, pady=6)
        self.i_assign_volunteer = ttk.Entry(frm_assignment, width=10); self.i_assign_volunteer.grid(row=1,column=1, pady=6, sticky='w')
        ttk.Label(frm_assignment, text="Camp ID*").grid(row=2,column=0,sticky='e', padx=6, pady=6)
        self.i_assign_camp = ttk.Entry(frm_assignment, width=10); self.i_assign_camp.grid(row=2,column=1, pady=6, sticky='w')
        ttk.Label(frm_assignment, text="Role").grid(row=3,column=0,sticky='e', padx=6, pady=6)
        self.i_assign_role = ttk.Entry(frm_assignment, width=20); self.i_assign_role.insert(0, "care"); self.i_assign_role.grid(row=3,column=1, pady=6, sticky='w')
        ttk.Label(frm_assignment, text="Status").grid(row=4,column=0,sticky='e', padx=6, pady=6)
        self.i_assign_status = ttk.Combobox(frm_assignment, values=['active','completed','cancelled'], state='readonly', width=12)
        self.i_assign_status.set('active'); self.i_assign_status.grid(row=4,column=1, pady=6, sticky='w')
        ttk.Button(frm_assignment, text="Add Assignment", bootstyle="success-outline", command=self.insert_victim_assignment).grid(row=5,column=0,columnspan=2, pady=12)

        # Admin Alerts tab - FIXED (using grid consistently)
        frm_alerts = ttk.Frame(ins_notebook, padding=12); ins_notebook.add(frm_alerts, text="Admin Alerts")
        ttk.Label(frm_alerts, text="Message").grid(row=0,column=0,sticky='e', padx=6, pady=6)
        self.i_alert_message = ttk.Entry(frm_alerts, width=40); self.i_alert_message.grid(row=0,column=1, pady=6)
        ttk.Button(frm_alerts, text="Add Alert", bootstyle="success-outline", command=self.insert_admin_alert).grid(row=1,column=0,columnspan=2, pady=12)

        # Update Records page with enhanced styling
        update_frame = ttk.Frame(self.content, padding=20); self.pages['update'] = update_frame
        ttk.Label(update_frame, text="✏️ Update Records", font=("Segoe UI", 18, "bold"), foreground="#F1F5F9").pack(anchor='w', pady=(0,10))
        ttk.Label(update_frame, text="Select a table and record to update. Use View Tables to find record IDs.", font=("Segoe UI", 10), foreground="#CBD5E1").pack(anchor='w', pady=(0,15))
        
        update_top = ttk.Frame(update_frame); update_top.pack(fill='x', pady=10)
        ttk.Label(update_top, text="Select Table:", font=("Segoe UI", 11), foreground="#CBD5E1").pack(side='left', padx=8)
        self.update_table_combo = ttk.Combobox(update_top, values=tables, state='readonly', width=25, font=("Segoe UI", 10))
        self.update_table_combo.set('victim'); self.update_table_combo.pack(side='left', padx=8)
        ttk.Button(update_top, text="🔍 Load Record", bootstyle="primary", command=self.load_record_for_update, width=15).pack(side='left', padx=8)
        
        self.update_form_frame = ttk.Frame(update_frame); self.update_form_frame.pack(fill='both', expand=True, pady=15)
        ttk.Label(self.update_form_frame, text="Select a table and load a record to update it.", font=("Segoe UI", 11), foreground="#CBD5E1").pack(pady=30)
        
        # Delete Records page with enhanced styling
        delete_frame = ttk.Frame(self.content, padding=20); self.pages['delete'] = delete_frame
        ttk.Label(delete_frame, text="🗑️ Delete Records", font=("Segoe UI", 18, "bold"), foreground="#F1F5F9").pack(anchor='w', pady=(0,10))
        ttk.Label(delete_frame, text="Select a table and enter the ID of the record to delete.", font=("Segoe UI", 10), foreground="#CBD5E1").pack(anchor='w', pady=(0,15))
        
        delete_top = ttk.Frame(delete_frame); delete_top.pack(fill='x', pady=10)
        ttk.Label(delete_top, text="Select Table:", font=("Segoe UI", 11), foreground="#CBD5E1").pack(side='left', padx=8)
        self.delete_table_combo = ttk.Combobox(delete_top, values=tables, state='readonly', width=25, font=("Segoe UI", 10))
        self.delete_table_combo.set('victim'); self.delete_table_combo.pack(side='left', padx=8)
        ttk.Label(delete_top, text="Record ID:", font=("Segoe UI", 11), foreground="#CBD5E1").pack(side='left', padx=8)
        self.delete_id_entry = ttk.Entry(delete_top, width=15, font=("Segoe UI", 10)); self.delete_id_entry.pack(side='left', padx=8)
        ttk.Button(delete_top, text="⚠️ Delete Record", bootstyle="danger", command=self.delete_record, width=15).pack(side='left', padx=8)
        
        self.delete_status = ttk.Label(delete_frame, text="", font=("Segoe UI", 10, "bold"), foreground="#E74C3C")
        self.delete_status.pack(anchor='w', pady=15)

        # Aggregate Operations page with enhanced styling
        aggregate_frame = ttk.Frame(self.content, padding=20); self.pages['aggregate'] = aggregate_frame
        ttk.Label(aggregate_frame, text="📈 Aggregate Operations", font=("Segoe UI", 18, "bold"), foreground="#F1F5F9").pack(anchor='w', pady=(0,10))
        ttk.Label(aggregate_frame, text="Useful aggregate functions and analytics", font=("Segoe UI", 10), foreground="#CBD5E1").pack(anchor='w', pady=(0,15))
        
        # Operations grid with enhanced styling
        ops_frame = ttk.Frame(aggregate_frame); ops_frame.pack(fill='x', pady=10)
        
        # Row 1
        row1 = ttk.Frame(ops_frame); row1.pack(fill='x', pady=8)
        ttk.Button(row1, text="💰 SUM: Total Donations", bootstyle="info", command=self.get_total_donations, width=22).pack(side='left', padx=8)
        ttk.Button(row1, text="👥 COUNT: Volunteers by Camp", bootstyle="info", command=self.get_volunteers_by_camp, width=22).pack(side='left', padx=8)
        ttk.Button(row1, text="🏠 COUNT: Victims by Camp", bootstyle="info", command=self.get_victims_by_camp, width=22).pack(side='left', padx=8)
        ttk.Button(row1, text="📊 AVG: Camp Capacity Usage", bootstyle="info", command=self.get_camp_capacity_usage, width=22).pack(side='left', padx=8)
        
        # Row 2
        row2 = ttk.Frame(ops_frame); row2.pack(fill='x', pady=8)
        ttk.Button(row2, text="🏆 SUM: Top 5 Donors", bootstyle="info", command=self.get_top_donors, width=22).pack(side='left', padx=8)
        ttk.Button(row2, text="📦 SUM: Supply Inventory", bootstyle="info", command=self.get_supply_summary, width=22).pack(side='left', padx=8)
        ttk.Button(row2, text="🏥 COUNT: Medical Conditions", bootstyle="info", command=self.get_medical_summary, width=22).pack(side='left', padx=8)
        ttk.Button(row2, text="🔔 MAX: Recent Alerts", bootstyle="info", command=self.get_recent_alerts, width=22).pack(side='left', padx=8)
        
        # Row 3
        row3 = ttk.Frame(ops_frame); row3.pack(fill='x', pady=8)
        ttk.Button(row3, text="📋 GROUP BY: Donations Type", bootstyle="info", command=self.get_donations_by_type, width=22).pack(side='left', padx=8)
        ttk.Button(row3, text="✅ GROUP BY: Volunteer Availability", bootstyle="info", command=self.get_volunteer_availability, width=22).pack(side='left', padx=8)
        ttk.Button(row3, text="📝 GROUP BY: Assignment Status", bootstyle="info", command=self.get_assignment_status, width=22).pack(side='left', padx=8)
        ttk.Button(row3, text="🗑️ Clear Results", bootstyle="warning", command=self.clear_aggregate_results, width=22).pack(side='left', padx=8)
        
        # Row 4 - Nested Query
        row4 = ttk.Frame(ops_frame); row4.pack(fill='x', pady=8)
        ttk.Button(row4, text="🔍 NESTED: Victims in High-Capacity Camps", bootstyle="info", command=self.get_victims_in_high_capacity_camps, width=22).pack(side='left', padx=8)
        
        self.aggregate_result_box = tk.Text(aggregate_frame, height=20, font=("Consolas", 10), wrap="word")
        self.aggregate_result_box.pack(fill='both', expand=True, pady=15)

        # triggers page - MODIFIED
        triggers_frame = ttk.Frame(self.content, padding=12)
        self.pages['triggers'] = triggers_frame
        self.trigger1_result_frame = None
        self.trigger2_result_frame = None

        # procedures/functions page - MODIFIED
        procs_frame = ttk.Frame(self.content, padding=12)
        self.pages['procs'] = procs_frame
        self.proc1_result_frame = None
        self.proc2_result_frame = None
        self.func1_result_frame = None
        self.func2_result_frame = None

        # reports with enhanced styling
        reports_frame = ttk.Frame(self.content, padding=20); self.pages['reports'] = reports_frame
        ttk.Label(reports_frame, text="📄 Reports & Analytics", font=("Segoe UI", 18, "bold"), foreground="#F1F5F9").pack(anchor='w', pady=(0,15))
        rpt_btns = ttk.Frame(reports_frame); rpt_btns.pack(fill='x', pady=10)
        ttk.Button(rpt_btns, text="📊 Camp Occupancy Chart", bootstyle="primary", command=self.show_camp_occupancy_chart, width=20).pack(side='left', padx=8)
        ttk.Button(rpt_btns, text="👥 Volunteer Breakdown Chart", bootstyle="primary", command=self.show_volunteer_breakdown_chart, width=22).pack(side='left', padx=8)
        ttk.Button(rpt_btns, text="📗 Export → Excel", bootstyle="success", command=self.export_report_excel, width=18).pack(side='left', padx=8)
        ttk.Button(rpt_btns, text="📕 Export → PDF", bootstyle="success", command=self.export_report_pdf, width=18).pack(side='left', padx=8)
        self.reports_box = tk.Text(reports_frame, height=12, font=("Consolas", 10), wrap="word")
        self.reports_box.pack(fill='both', expand=True, pady=15)
        self.chart_area = ttk.Frame(reports_frame); self.chart_area.pack(fill='both', expand=True, pady=(10,0))

        # assets with enhanced styling
        assets_frame = ttk.Frame(self.content, padding=20); self.pages['assets'] = assets_frame
        ttk.Label(assets_frame, text="🖼️ Assets", font=("Segoe UI", 18, "bold"), foreground="#F1F5F9").pack(anchor='w', pady=(0,10))
        ttk.Label(assets_frame, text="Upload images to replace placeholders (logo, banner, card images).", font=("Segoe UI", 10), foreground="#CBD5E1").pack(anchor='w', pady=(0,15))
        ttk.Button(assets_frame, text="📷 Upload Logo", bootstyle="primary", command=lambda: self.upload_asset("logo"), width=20).pack(pady=8, anchor='w')
        ttk.Button(assets_frame, text="🖼️ Upload Banner", bootstyle="primary", command=lambda: self.upload_asset("banner"), width=20).pack(pady=8, anchor='w')
        ttk.Button(assets_frame, text="🖼️ Upload Card Image", bootstyle="primary", command=lambda: self.upload_asset("card_placeholder"), width=20).pack(pady=8, anchor='w')

        # user management with enhanced styling
        user_frame = ttk.Frame(self.content, padding=20); self.pages['users'] = user_frame
        ttk.Label(user_frame, text="👥 User Management", font=("Segoe UI", 18, "bold"), foreground="#F1F5F9").pack(anchor='w', pady=(0,15))
        ttk.Button(user_frame, text="➕ Create Admin User (DB)", bootstyle="success", command=self.create_local_admin_prompt, width=25).pack(pady=8, anchor='w')
        ttk.Button(user_frame, text="📋 List Admins (DB)", bootstyle="info", command=self.list_admins, width=25).pack(pady=8, anchor='w')
        self.admins_box = tk.Text(user_frame, height=12, font=("Consolas", 10), wrap="word")
        self.admins_box.pack(fill='both', expand=True, pady=15)
        
        # Search page
        search_page = ttk.Frame(self.content, padding=20); self.pages['search'] = search_page
        ttk.Label(search_page, text="🔍 Global Search", font=("Segoe UI", 18, "bold"), foreground="#F1F5F9").pack(anchor='w', pady=(0,15))
        ttk.Label(search_page, text="Search across all tables in the database", font=("Segoe UI", 10), foreground="#CBD5E1").pack(anchor='w', pady=(0,15))
        search_input_frame = ttk.Frame(search_page); search_input_frame.pack(fill='x', pady=10)
        ttk.Label(search_input_frame, text="Search Query:", font=("Segoe UI", 11), foreground="#CBD5E1").pack(side='left', padx=8)
        self.global_search_entry = ttk.Entry(search_input_frame, width=50, font=("Segoe UI", 10))
        self.global_search_entry.pack(side='left', padx=8, fill='x', expand=True)
        ttk.Button(search_input_frame, text="🔍 Search", bootstyle="primary", command=self.perform_global_search, width=12).pack(side='left', padx=8)
        ttk.Button(search_input_frame, text="Clear", bootstyle="secondary-outline", command=self.clear_global_search, width=10).pack(side='left', padx=8)
        self.search_results_frame = ttk.Frame(search_page); self.search_results_frame.pack(fill='both', expand=True, pady=15)
        
        # Settings page
        settings_page = ttk.Frame(self.content, padding=20); self.pages['settings'] = settings_page
        ttk.Label(settings_page, text="⚙️ Settings", font=("Segoe UI", 18, "bold"), foreground="#F1F5F9").pack(anchor='w', pady=(0,15))
        settings_notebook = ttk.Notebook(settings_page); settings_notebook.pack(fill='both', expand=True, pady=(10,0))
        
        # General settings
        general_frame = ttk.Frame(settings_notebook, padding=25); settings_notebook.add(general_frame, text="⚙️ General")
        ttk.Label(general_frame, text="Theme:", font=("Segoe UI", 11), foreground="#CBD5E1").grid(row=0, column=0, sticky='w', pady=10)
        self.theme_var = tk.StringVar(value="superhero")
        theme_frame = ttk.Frame(general_frame); theme_frame.grid(row=0, column=1, sticky='w', padx=20, pady=10)
        ttk.Radiobutton(theme_frame, text="Superhero (Dark)", variable=self.theme_var, value="superhero", command=self.change_theme).pack(side='left', padx=10)
        ttk.Radiobutton(theme_frame, text="Darkly (Dark)", variable=self.theme_var, value="darkly", command=self.change_theme).pack(side='left', padx=10)
        ttk.Label(general_frame, text="Auto-refresh interval:", font=("Segoe UI", 11), foreground="#CBD5E1").grid(row=1, column=0, sticky='w', pady=10)
        self.refresh_var = tk.StringVar(value="30")
        refresh_combo = ttk.Combobox(general_frame, textvariable=self.refresh_var, values=["10", "30", "60", "120"], width=15, state='readonly')
        refresh_combo.grid(row=1, column=1, sticky='w', padx=20, pady=10)
        
        # Database settings
        db_settings_frame = ttk.Frame(settings_notebook, padding=25); settings_notebook.add(db_settings_frame, text="💾 Database")
        ttk.Label(db_settings_frame, text="Backup Location:", font=("Segoe UI", 11), foreground="#CBD5E1").grid(row=0, column=0, sticky='w', pady=10)
        backup_frame = ttk.Frame(db_settings_frame); backup_frame.grid(row=0, column=1, sticky='ew', padx=20, pady=10)
        self.backup_path_var = tk.StringVar(value=os.path.join(BASE_DIR, "backups"))
        ttk.Entry(backup_frame, textvariable=self.backup_path_var, width=40).pack(side='left', fill='x', expand=True)
        ttk.Button(backup_frame, text="Browse", bootstyle="secondary", command=self.browse_backup_path, width=10).pack(side='left', padx=8)
        ttk.Button(db_settings_frame, text="💾 Create Backup Now", bootstyle="success", command=self.backup_database, width=20).grid(row=1, column=0, columnspan=2, pady=20)
        ttk.Button(db_settings_frame, text="📥 Restore from Backup", bootstyle="warning", command=self.restore_database, width=20).grid(row=2, column=0, columnspan=2, pady=10)

        # hide all pages to start
        for p in self.pages.values():
            p.place_forget()

    # ---------------------
    # Page controls (instant show)
    # ---------------------
    def show_landing(self):
        self.landing_frame.lift()
        for p in self.pages.values():
            p.place_forget()
        for b in self.nav_buttons.values():
            b.state(["disabled"])
        self.conn_status_label.config(text="Status: Not connected", foreground="#E74C3C")
        self.header_label.config(text="Please sign in & connect to the database")
        self.user_label.config(text="Not signed in")

    def _show_page(self, key, title=None):
        if not self.conn or not getattr(self.conn, "is_connected", lambda: False)():
            messagebox.showwarning("Not connected", "Please connect to the database first.")
            return
        self.landing_frame.place_forget()
        # hide all then show the requested page (instant)
        for p in self.pages.values():
            p.place_forget()
        page = self.pages.get(key)
        if page:
            page.place(x=0, y=90, relwidth=1, relheight=1, height=-90)
        if title:
            self.header_label.config(text=title)
            self.breadcrumb_label.config(text=title)
        for b in self.nav_buttons.values():
            b.state(["!disabled"])
        
        # Update dashboard statistics when showing home
        if key == 'home':
            self.update_dashboard_stats()

    def show_dashboard_home(self): return self._show_page("home", title="Dashboard Home")
    def show_view_tables(self): return self._show_page("view", title="View Tables")
    def show_insert(self): return self._show_page("insert", title="Insert Records")
    def show_update(self): return self._show_page("update", title="Update Records")
    def show_delete(self): return self._show_page("delete", title="Delete Records")
    def show_aggregate_ops(self): return self._show_page("aggregate", title="Aggregate Operations")
    def show_reports(self): return self._show_page("reports", title="Reports & Analytics")
    def show_assets(self): return self._show_page("assets", title="Assets")
    def show_user_mgmt(self): return self._show_page("users", title="User Management")

    # ---------------------
    # NEW: Triggers & Procedures/Functions Pages
    # ---------------------
    def show_triggers(self):
        """Show triggers page with modern demo interface"""
        self._show_page("triggers", title="Database Triggers")
        self._build_triggers_demo()

    def show_procs(self):
        """Show procedures/functions page with modern demo interface"""
        self._show_page("procs", title="Procedures & Functions")
        self._build_procedures_functions_demo()

    def _build_triggers_demo(self):
        """Build modern triggers demonstration interface"""
        if not hasattr(self, 'triggers_frame'):
            return
        
        # Clear existing content
        for widget in self.triggers_frame.winfo_children():
            widget.destroy()
        
        # Main container with scroll
        main_container = ttk.Frame(self.triggers_frame)
        main_container.pack(fill='both', expand=True)
        
        # Create canvas and scrollbar
        canvas = tk.Canvas(main_container, highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_container, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Header
        header_frame = ttk.Frame(scrollable_frame)
        header_frame.pack(fill='x', padx=20, pady=20)
        
        ttk.Label(header_frame, text="🔔 Database Triggers", font=("Segoe UI", 24, "bold"), 
                  bootstyle="primary").pack(anchor='w')
        ttk.Label(header_frame, text="Automated actions that respond to database events", 
                  font=("Segoe UI", 12), foreground="#666").pack(anchor='w', pady=(5,0))
        
        # Trigger 1: Auto Update Donor's Total Donations
        trigger1_card = ttk.Frame(scrollable_frame, padding=25, relief="raised", bootstyle="light")
        trigger1_card.pack(fill='x', padx=20, pady=15)
        
        # Header with icon
        trigger1_header = ttk.Frame(trigger1_card)
        trigger1_header.pack(fill='x', pady=(0,15))
        
        ttk.Label(trigger1_header, text="💰", font=("Segoe UI", 20)).pack(side='left', padx=(0,10))
        ttk.Label(trigger1_header, text="Auto Update Donor's Total Donations", 
                  font=("Segoe UI", 16, "bold")).pack(side='left')
        
        ttk.Label(trigger1_card, text="Automatically updates total donations for each donor whenever a new donation is recorded", 
                  font=("Segoe UI", 11), foreground="#555").pack(anchor='w')
        
        # Demo section
        demo_frame = ttk.Frame(trigger1_card)
        demo_frame.pack(fill='x', pady=20)
        
        # Left side - controls
        controls_frame = ttk.Frame(demo_frame)
        controls_frame.pack(side='left', fill='y', padx=(0,20))
        
        ttk.Label(controls_frame, text="Demonstration:", font=("Segoe UI", 12, "bold")).pack(anchor='w', pady=(0,10))
        
        btn_frame = ttk.Frame(controls_frame)
        btn_frame.pack(fill='x')
        
        ttk.Button(btn_frame, text="📊 Show Donor Status", bootstyle="outline-info", 
                   command=lambda: self.show_donor_status(1), width=20).pack(pady=5)
        ttk.Button(btn_frame, text="🎁 Record New Donation", bootstyle="success", 
                   command=self.record_new_donation, width=20).pack(pady=5)
        ttk.Button(btn_frame, text="🔄 Refresh Status", bootstyle="outline-secondary", 
                   command=lambda: self.show_donor_status(1), width=20).pack(pady=5)
        
        # Right side - results
        self.trigger1_result_frame = ttk.Frame(demo_frame)
        self.trigger1_result_frame.pack(side='right', fill='both', expand=True)
        
        # Trigger 2: Low Stock Alert
        trigger2_card = ttk.Frame(scrollable_frame, padding=25, relief="raised", bootstyle="light")
        trigger2_card.pack(fill='x', padx=20, pady=15)
        
        # Header with icon
        trigger2_header = ttk.Frame(trigger2_card)
        trigger2_header.pack(fill='x', pady=(0,15))
        
        ttk.Label(trigger2_header, text="⚠️", font=("Segoe UI", 20)).pack(side='left', padx=(0,10))
        ttk.Label(trigger2_header, text="Low Stock Alert System", 
                  font=("Segoe UI", 16, "bold")).pack(side='left')
        
        ttk.Label(trigger2_card, text="Automatically flags low stock items and creates alerts for administrators", 
                  font=("Segoe UI", 11), foreground="#555").pack(anchor='w')
        
        # Demo section
        demo_frame2 = ttk.Frame(trigger2_card)
        demo_frame2.pack(fill='x', pady=20)
        
        # Left side - controls
        controls_frame2 = ttk.Frame(demo_frame2)
        controls_frame2.pack(side='left', fill='y', padx=(0,20))
        
        ttk.Label(controls_frame2, text="Demonstration:", font=("Segoe UI", 12, "bold")).pack(anchor='w', pady=(0,10))
        
        btn_frame2 = ttk.Frame(controls_frame2)
        btn_frame2.pack(fill='x')
        
        ttk.Button(btn_frame2, text="📦 Add Low Stock Item", bootstyle="warning", 
                   command=self.add_low_stock_item, width=20).pack(pady=5)
        ttk.Button(btn_frame2, text="🔔 View Recent Alerts", bootstyle="outline-info", 
                   command=self.view_recent_alerts, width=20).pack(pady=5)
        
        # Right side - results
        self.trigger2_result_frame = ttk.Frame(demo_frame2)
        self.trigger2_result_frame.pack(side='right', fill='both', expand=True)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def _build_procedures_functions_demo(self):
        """Build modern procedures and functions demonstration interface"""
        if not hasattr(self, 'procs_frame'):
            return
        
        # Clear existing content
        for widget in self.procs_frame.winfo_children():
            widget.destroy()
        
        # Main container with scroll
        main_container = ttk.Frame(self.procs_frame)
        main_container.pack(fill='both', expand=True)
        
        # Create canvas and scrollbar
        canvas = tk.Canvas(main_container, highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_container, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Header
        header_frame = ttk.Frame(scrollable_frame)
        header_frame.pack(fill='x', padx=20, pady=20)
        
        ttk.Label(header_frame, text="⚡ Procedures & Functions", font=("Segoe UI", 24, "bold"), 
                  bootstyle="primary").pack(anchor='w')
        ttk.Label(header_frame, text="Reusable database operations and calculations", 
                  font=("Segoe UI", 12), foreground="#666").pack(anchor='w', pady=(5,0))
        
        # Procedures Section
        proc_section = ttk.LabelFrame(scrollable_frame, text="📋 Stored Procedures", padding=20)
        proc_section.pack(fill='x', padx=20, pady=15)
        
        # Procedure 1: Add Volunteer
        proc1_card = ttk.Frame(proc_section, padding=20, relief="solid", bootstyle="light")
        proc1_card.pack(fill='x', pady=10)
        
        ttk.Label(proc1_card, text="👥 Add Volunteer", font=("Segoe UI", 14, "bold")).pack(anchor='w')
        ttk.Label(proc1_card, text="Simplifies volunteer registration with automatic availability setting", 
                  font=("Segoe UI", 10), foreground="#555").pack(anchor='w', pady=(0,15))
        
        # Input form
        form_frame = ttk.Frame(proc1_card)
        form_frame.pack(fill='x', pady=10)
        
        # Row 1
        row1 = ttk.Frame(form_frame)
        row1.pack(fill='x', pady=5)
        ttk.Label(row1, text="Name:", width=12).pack(side='left')
        self.proc_vol_name = ttk.Entry(row1, width=25)
        self.proc_vol_name.pack(side='left', padx=5)
        self.proc_vol_name.insert(0, "Asha Kumar")
        
        ttk.Label(row1, text="Contact:", width=12).pack(side='left', padx=(20,0))
        self.proc_vol_contact = ttk.Entry(row1, width=15)
        self.proc_vol_contact.pack(side='left', padx=5)
        self.proc_vol_contact.insert(0, "9876543210")
        
        # Row 2
        row2 = ttk.Frame(form_frame)
        row2.pack(fill='x', pady=5)
        ttk.Label(row2, text="Camp ID:", width=12).pack(side='left')
        self.proc_vol_camp = ttk.Entry(row2, width=10)
        self.proc_vol_camp.pack(side='left', padx=5)
        self.proc_vol_camp.insert(0, "2")
        
        ttk.Button(row2, text="🚀 Register Volunteer", bootstyle="success", 
                   command=self.register_volunteer).pack(side='left', padx=20)
        
        # Results area
        self.proc1_result_frame = ttk.Frame(proc1_card)
        self.proc1_result_frame.pack(fill='x', pady=10)
        
        # Procedure 2: Restock Supply
        proc2_card = ttk.Frame(proc_section, padding=20, relief="solid", bootstyle="light")
        proc2_card.pack(fill='x', pady=10)
        
        ttk.Label(proc2_card, text="📦 Restock Supply", font=("Segoe UI", 14, "bold")).pack(anchor='w')
        ttk.Label(proc2_card, text="Manages stock restocking efficiently with quantity updates", 
                  font=("Segoe UI", 10), foreground="#555").pack(anchor='w', pady=(0,15))
        
        # Input form
        form_frame2 = ttk.Frame(proc2_card)
        form_frame2.pack(fill='x', pady=10)
        
        # Row 1
        row1_2 = ttk.Frame(form_frame2)
        row1_2.pack(fill='x', pady=5)
        ttk.Label(row1_2, text="Item Name:", width=12).pack(side='left')
        self.proc_supply_item = ttk.Entry(row1_2, width=20)
        self.proc_supply_item.pack(side='left', padx=5)
        self.proc_supply_item.insert(0, "Rice Bags")
        
        ttk.Label(row1_2, text="Camp ID:", width=10).pack(side='left', padx=(10,0))
        self.proc_supply_camp = ttk.Entry(row1_2, width=8)
        self.proc_supply_camp.pack(side='left', padx=5)
        self.proc_supply_camp.insert(0, "1")
        
        # Row 2
        row2_2 = ttk.Frame(form_frame2)
        row2_2.pack(fill='x', pady=5)
        ttk.Label(row2_2, text="Quantity:", width=12).pack(side='left')
        self.proc_supply_qty = ttk.Entry(row2_2, width=10)
        self.proc_supply_qty.pack(side='left', padx=5)
        self.proc_supply_qty.insert(0, "50")
        
        ttk.Button(row2_2, text="🔄 Restock Items", bootstyle="success", 
                   command=self.restock_supply).pack(side='left', padx=20)
        
        # Results area
        self.proc2_result_frame = ttk.Frame(proc2_card)
        self.proc2_result_frame.pack(fill='x', pady=10)
        
        # Functions Section
        func_section = ttk.LabelFrame(scrollable_frame, text="🧮 Stored Functions", padding=20)
        func_section.pack(fill='x', padx=20, pady=15)
        
        func_row = ttk.Frame(func_section)
        func_row.pack(fill='x')
        
        # Function 1: Get Donor Total
        func1_card = ttk.Frame(func_row, padding=20, relief="solid", bootstyle="light")
        func1_card.pack(side='left', fill='both', expand=True, padx=(0,10))
        
        ttk.Label(func1_card, text="💰 Donor Total", font=("Segoe UI", 14, "bold")).pack(anchor='w')
        ttk.Label(func1_card, text="Calculates total donations for any donor", 
                  font=("Segoe UI", 10), foreground="#555").pack(anchor='w', pady=(0,15))
        
        func1_input = ttk.Frame(func1_card)
        func1_input.pack(fill='x', pady=10)
        
        ttk.Label(func1_input, text="Donor ID:").pack(side='left')
        self.func_donor_id = ttk.Entry(func1_input, width=8)
        self.func_donor_id.pack(side='left', padx=5)
        self.func_donor_id.insert(0, "1")
        
        ttk.Button(func1_input, text="📊 Calculate Total", bootstyle="info", 
                   command=self.calculate_donor_total).pack(side='left', padx=10)
        
        self.func1_result_frame = ttk.Frame(func1_card)
        self.func1_result_frame.pack(fill='x', pady=10)
        
        # Function 2: Count Volunteers in Camp
        func2_card = ttk.Frame(func_row, padding=20, relief="solid", bootstyle="light")
        func2_card.pack(side='right', fill='both', expand=True, padx=(10,0))
        
        ttk.Label(func2_card, text="👥 Camp Volunteers", font=("Segoe UI", 14, "bold")).pack(anchor='w')
        ttk.Label(func2_card, text="Counts volunteers currently working in each relief camp", 
                  font=("Segoe UI", 10), foreground="#555").pack(anchor='w', pady=(0,15))
        
        func2_input = ttk.Frame(func2_card)
        func2_input.pack(fill='x', pady=10)
        
        ttk.Label(func2_input, text="Camp ID:").pack(side='left')
        self.func_camp_id = ttk.Entry(func2_input, width=8)
        self.func_camp_id.pack(side='left', padx=5)
        self.func_camp_id.insert(0, "1")
        
        ttk.Button(func2_input, text="🔢 Count Volunteers", bootstyle="info", 
                   command=self.count_camp_volunteers).pack(side='left', padx=10)
        
        self.func2_result_frame = ttk.Frame(func2_card)
        self.func2_result_frame.pack(fill='x', pady=10)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    # TRIGGER METHODS
    def show_donor_status(self, donor_id):
        """Show donor status with visual styling"""
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect to database first.")
            return
        
        try:
            self.cursor.execute("SELECT DonorID, DonorName, Total_Donations FROM donor WHERE DonorID = %s", (donor_id,))
            result = self.cursor.fetchone()
            
            # Clear previous results
            for widget in self.trigger1_result_frame.winfo_children():
                widget.destroy()
            
            if result:
                status_card = ttk.Frame(self.trigger1_result_frame, padding=15, relief="solid", bootstyle="secondary")
                status_card.pack(fill='x')
                
                ttk.Label(status_card, text="🏷️ Donor Information", font=("Segoe UI", 12, "bold")).pack(anchor='w')
                
                info_frame = ttk.Frame(status_card)
                info_frame.pack(fill='x', pady=10)
                
                ttk.Label(info_frame, text=f"ID: {result[0]}", font=("Segoe UI", 10)).pack(anchor='w')
                ttk.Label(info_frame, text=f"Name: {result[1]}", font=("Segoe UI", 10)).pack(anchor='w')
                
                # Total donations with emphasis
                total_frame = ttk.Frame(info_frame)
                total_frame.pack(fill='x', pady=5)
                ttk.Label(total_frame, text="Total Donations:", font=("Segoe UI", 11, "bold")).pack(side='left')
                amount_label = ttk.Label(total_frame, text=f"${result[2] or 0:,.2f}", 
                                       font=("Segoe UI", 11, "bold"), foreground="#27ae60")
                amount_label.pack(side='left', padx=5)
                
            else:
                ttk.Label(self.trigger1_result_frame, text="❌ Donor not found", 
                         font=("Segoe UI", 11), foreground="#e74c3c").pack()
                
        except Error as e:
            messagebox.showerror("Error", f"Could not retrieve donor information: {e}")

    def record_new_donation(self):
        """Record a new donation to demonstrate trigger"""
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect to database first.")
            return
        
        try:
            # Insert test donation
            query = """INSERT INTO donation (DonorID, Amount, DonationType, Description, AllocatedCampID)
                       VALUES (1, 1500, 'cash', 'Flood relief donation', 2)"""
            self.cursor.execute(query)
            self.conn.commit()
            
            # Show success message
            for widget in self.trigger1_result_frame.winfo_children():
                widget.destroy()
            
            success_card = ttk.Frame(self.trigger1_result_frame, padding=15, relief="solid", bootstyle="success")
            success_card.pack(fill='x')
            
            ttk.Label(success_card, text="✅ Donation Recorded Successfully!", font=("Segoe UI", 12, "bold")).pack(anchor='w')
            ttk.Label(success_card, text="• Amount: $1,500.00", font=("Segoe UI", 10)).pack(anchor='w')
            ttk.Label(success_card, text="• Type: Cash Donation", font=("Segoe UI", 10)).pack(anchor='w')
            ttk.Label(success_card, text="• Trigger will automatically update donor total", 
                     font=("Segoe UI", 9), foreground="#666").pack(anchor='w', pady=(5,0))
            
            messagebox.showinfo("Success", "Donation recorded! The trigger will automatically update the donor's total.")
            
        except Error as e:
            messagebox.showerror("Error", f"Could not record donation: {e}")

    def add_low_stock_item(self):
        """Add low stock item to demonstrate trigger"""
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect to database first.")
            return
        
        try:
            # Insert low stock supply item
            query = """INSERT INTO supply (ItemName, Quantity, Unit, CampID)
                       VALUES ('First Aid Kits', 10, 'boxes', 1)"""
            self.cursor.execute(query)
            self.conn.commit()
            
            # Show success message
            for widget in self.trigger2_result_frame.winfo_children():
                widget.destroy()
            
            alert_card = ttk.Frame(self.trigger2_result_frame, padding=15, relief="solid", bootstyle="warning")
            alert_card.pack(fill='x')
            
            ttk.Label(alert_card, text="⚠️ Low Stock Item Added", font=("Segoe UI", 12, "bold")).pack(anchor='w')
            ttk.Label(alert_card, text="• Item: First Aid Kits", font=("Segoe UI", 10)).pack(anchor='w')
            ttk.Label(alert_card, text="• Quantity: 10 boxes", font=("Segoe UI", 10)).pack(anchor='w')
            ttk.Label(alert_card, text="• Trigger will generate admin alert", 
                     font=("Segoe UI", 9), foreground="#666").pack(anchor='w', pady=(5,0))
            
        except Error as e:
            messagebox.showerror("Error", f"Could not add low stock item: {e}")

    def view_recent_alerts(self):
        """View recent admin alerts from low stock trigger"""
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect to database first.")
            return
        
        try:
            self.cursor.execute("SELECT * FROM admin_alerts ORDER BY CreatedAt DESC LIMIT 5")
            results = self.cursor.fetchall()
            
            # Clear previous results
            for widget in self.trigger2_result_frame.winfo_children():
                widget.destroy()
            
            if results:
                alerts_card = ttk.Frame(self.trigger2_result_frame, padding=15, relief="solid", bootstyle="info")
                alerts_card.pack(fill='x')
                
                ttk.Label(alerts_card, text="📋 Recent Admin Alerts", font=("Segoe UI", 12, "bold")).pack(anchor='w')
                
                for alert in results:
                    alert_frame = ttk.Frame(alerts_card)
                    alert_frame.pack(fill='x', pady=8)
                    
                    ttk.Label(alert_frame, text="🔔", font=("Segoe UI", 12)).pack(side='left')
                    msg_frame = ttk.Frame(alert_frame)
                    msg_frame.pack(side='left', fill='x', expand=True, padx=5)
                    ttk.Label(msg_frame, text=alert[1], font=("Segoe UI", 9), wraplength=400).pack(anchor='w')
                    ttk.Label(msg_frame, text=alert[2].strftime("%Y-%m-%d %H:%M"), 
                             font=("Segoe UI", 8), foreground="#666").pack(anchor='w')
            else:
                ttk.Label(self.trigger2_result_frame, text="📭 No recent alerts", 
                         font=("Segoe UI", 11), foreground="#666").pack()
                
        except Error as e:
            messagebox.showerror("Error", f"Could not retrieve alerts: {e}")

    # PROCEDURE METHODS
    def register_volunteer(self):
        """Call the AddVolunteer stored procedure"""
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect to database first.")
            return
        
        name = self.proc_vol_name.get().strip()
        contact = self.proc_vol_contact.get().strip()
        camp_id = self.proc_vol_camp.get().strip()
        
        if not name or not contact or not camp_id:
            messagebox.showwarning("Validation", "Please fill all volunteer information fields.")
            return
        
        try:
            # Call stored procedure
            self.cursor.callproc("AddVolunteer", (name, contact, int(camp_id)))
            self.conn.commit()
            
            # Show the newly added volunteer
            self.cursor.execute("SELECT * FROM volunteer WHERE Name = %s ORDER BY VolunteerID DESC LIMIT 1", (name,))
            result = self.cursor.fetchone()
            
            # Clear previous results
            for widget in self.proc1_result_frame.winfo_children():
                widget.destroy()
            
            if result:
                success_card = ttk.Frame(self.proc1_result_frame, padding=15, relief="solid", bootstyle="success")
                success_card.pack(fill='x')
                
                ttk.Label(success_card, text="✅ Volunteer Registered Successfully!", font=("Segoe UI", 12, "bold")).pack(anchor='w')
                
                info_frame = ttk.Frame(success_card)
                info_frame.pack(fill='x', pady=10)
                
                ttk.Label(info_frame, text=f"Volunteer ID: {result[0]}", font=("Segoe UI", 10)).pack(anchor='w')
                ttk.Label(info_frame, text=f"Name: {result[1]}", font=("Segoe UI", 10)).pack(anchor='w')
                ttk.Label(info_frame, text=f"Contact: {result[3]}", font=("Segoe UI", 10)).pack(anchor='w')
                ttk.Label(info_frame, text=f"Camp ID: {result[4]}", font=("Segoe UI", 10)).pack(anchor='w')
                ttk.Label(info_frame, text=f"Availability: {result[6]}", font=("Segoe UI", 10)).pack(anchor='w')
                
            messagebox.showinfo("Success", "Volunteer registered successfully!")
            
        except Error as e:
            messagebox.showerror("Error", f"Could not register volunteer: {e}")

    def restock_supply(self):
        """Call the RestockSupply stored procedure"""
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect to database first.")
            return
        
        item_name = self.proc_supply_item.get().strip()
        camp_id = self.proc_supply_camp.get().strip()
        quantity = self.proc_supply_qty.get().strip()
        
        if not item_name or not camp_id or not quantity:
            messagebox.showwarning("Validation", "Please fill all supply restocking fields.")
            return
        
        try:
            # Show before state
            self.cursor.execute("SELECT ItemName, Quantity FROM supply WHERE ItemName = %s AND CampID = %s", 
                               (item_name, int(camp_id)))
            before = self.cursor.fetchone()
            
            # Clear previous results
            for widget in self.proc2_result_frame.winfo_children():
                widget.destroy()
            
            result_card = ttk.Frame(self.proc2_result_frame, padding=15, relief="solid", bootstyle="info")
            result_card.pack(fill='x')
            
            if before:
                ttk.Label(result_card, text="📊 Stock Update Summary", font=("Segoe UI", 12, "bold")).pack(anchor='w')
                
                # Before state
                before_frame = ttk.Frame(result_card)
                before_frame.pack(fill='x', pady=5)
                ttk.Label(before_frame, text="Before:", font=("Segoe UI", 10, "bold")).pack(side='left')
                ttk.Label(before_frame, text=f"{before[0]}: {before[1]} units", 
                         font=("Segoe UI", 10)).pack(side='left', padx=10)
            
            # Call stored procedure
            self.cursor.callproc("RestockSupply", (item_name, int(camp_id), int(quantity)))
            self.conn.commit()
            
            # Show after state
            self.cursor.execute("SELECT ItemName, Quantity FROM supply WHERE ItemName = %s AND CampID = %s", 
                               (item_name, int(camp_id)))
            after = self.cursor.fetchone()
            
            if after:
                # After state
                after_frame = ttk.Frame(result_card)
                after_frame.pack(fill='x', pady=5)
                ttk.Label(after_frame, text="After:", font=("Segoe UI", 10, "bold")).pack(side='left')
                ttk.Label(after_frame, text=f"{after[0]}: {after[1]} units", 
                         font=("Segoe UI", 10, "bold"), foreground="#27ae60").pack(side='left', padx=10)
                
                ttk.Label(result_card, text="✅ Restocking completed successfully!", 
                         font=("Segoe UI", 10, "bold"), foreground="#27ae60").pack(anchor='w', pady=(10,0))
            
            messagebox.showinfo("Success", "Supply restocked successfully!")
            
        except Error as e:
            messagebox.showerror("Error", f"Could not restock supply: {e}")

    # FUNCTION METHODS
    def calculate_donor_total(self):
        """Call the GetDonorTotal stored function"""
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect to database first.")
            return
        
        donor_id = self.func_donor_id.get().strip()
        
        if not donor_id:
            messagebox.showwarning("Validation", "Please enter a Donor ID.")
            return
        
        try:
            # Call stored function using SELECT
            self.cursor.execute("SELECT GetDonorTotal(%s) AS Total_Donations", (int(donor_id),))
            result = self.cursor.fetchone()
            
            # Clear previous results
            for widget in self.func1_result_frame.winfo_children():
                widget.destroy()
            
            result_card = ttk.Frame(self.func1_result_frame, padding=15, relief="solid", bootstyle="primary")
            result_card.pack(fill='x')
            
            ttk.Label(result_card, text="💰 Donation Summary", font=("Segoe UI", 12, "bold")).pack(anchor='w')
            
            info_frame = ttk.Frame(result_card)
            info_frame.pack(fill='x', pady=10)
            
            ttk.Label(info_frame, text=f"Donor ID: {donor_id}", font=("Segoe UI", 10)).pack(anchor='w')
            
            total_frame = ttk.Frame(info_frame)
            total_frame.pack(fill='x', pady=5)
            ttk.Label(total_frame, text="Total Donations:", font=("Segoe UI", 11, "bold")).pack(side='left')
            amount_label = ttk.Label(total_frame, text=f"${result[0]:,.2f}", 
                                   font=("Segoe UI", 11, "bold"), foreground="#e67e22")
            amount_label.pack(side='left', padx=5)
            
        except Error as e:
            messagebox.showerror("Error", f"Could not calculate donor total: {e}")

    def count_camp_volunteers(self):
        """Call the CountVolunteersInCamp stored function"""
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect to database first.")
            return
        
        camp_id = self.func_camp_id.get().strip()
        
        if not camp_id:
            messagebox.showwarning("Validation", "Please enter a Camp ID.")
            return
        
        try:
            # Call stored function using SELECT
            self.cursor.execute("SELECT CountVolunteersInCamp(%s) AS Total_Volunteers", (int(camp_id),))
            result = self.cursor.fetchone()
            
            # Clear previous results
            for widget in self.func2_result_frame.winfo_children():
                widget.destroy()
            
            result_card = ttk.Frame(self.func2_result_frame, padding=15, relief="solid", bootstyle="primary")
            result_card.pack(fill='x')
            
            ttk.Label(result_card, text="👥 Volunteer Count", font=("Segoe UI", 12, "bold")).pack(anchor='w')
            
            info_frame = ttk.Frame(result_card)
            info_frame.pack(fill='x', pady=10)
            
            ttk.Label(info_frame, text=f"Camp ID: {camp_id}", font=("Segoe UI", 10)).pack(anchor='w')
            
            count_frame = ttk.Frame(info_frame)
            count_frame.pack(fill='x', pady=5)
            ttk.Label(count_frame, text="Total Volunteers:", font=("Segoe UI", 11, "bold")).pack(side='left')
            count_label = ttk.Label(count_frame, text=f"{result[0]}", 
                                  font=("Segoe UI", 11, "bold"), foreground="#e67e22")
            count_label.pack(side='left', padx=5)
            
        except Error as e:
            messagebox.showerror("Error", f"Could not count volunteers: {e}")

    # ---------------------
    # Authentication & DB connect
    # ---------------------
    def signin_and_connect(self):
        admin_user = self.login_user.get().strip()
        admin_pass = self.login_pass.get().strip()
        host = self.host_entry.get().strip()
        db_user = self.db_user_entry.get().strip()
        db_pass = self.db_pass_entry.get()
        db = self.db_entry.get().strip()

        # connect to DB
        try:
            self.conn = mysql.connector.connect(host=host, user=db_user, password=db_pass, database=db)
            self.cursor = self.conn.cursor()
        except Error as e:
            messagebox.showerror("Connection Error", f"Could not connect to DB:\n{e}")
            self.conn = None; self.cursor = None
            return

        # ensure admins table exists (attempt)
        try:
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS admins (
                    AdminID INT AUTO_INCREMENT PRIMARY KEY,
                    Username VARCHAR(100) UNIQUE,
                    Password VARCHAR(255),
                    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            self.conn.commit()
        except Exception:
            pass

        # if no admins present, guide to create
        try:
            self.cursor.execute("SELECT COUNT(*) FROM admins")
            count = self.cursor.fetchone()[0]
        except Exception:
            count = 0

        if count == 0:
            messagebox.showinfo("No Admin Found", "No admin users found. Use 'Create Admin (if none)' to create first admin.")
            self.conn_status_label.config(text="Connected (no admin)", foreground="#F39C12")
            for b in self.nav_buttons.values(): b.state(["!disabled"])
            self.header_label.config(text="Connected — Create admin to sign in")
            self.user_label.config(text="Admin: none")
            self.landing_frame.place_forget()
            self.show_dashboard_home()
            return

        # verify admin credentials (plaintext for demo)
        try:
            self.cursor.execute("SELECT AdminID, Username FROM admins WHERE Username=%s AND Password=%s", (admin_user, admin_pass))
            row = self.cursor.fetchone()
            if row:
                self.current_user = row[1]
                self.user_label.config(text=f"Admin: {self.current_user}")
                self.conn_status_label.config(text="Status: Connected ✓", foreground="#27AE60")
                self.header_label.config(text=f"Connected — Welcome {self.current_user}")
                messagebox.showinfo("Signed in", f"Signed in as {self.current_user}")
                for b in self.nav_buttons.values(): b.state(["!disabled"])
                self.landing_frame.place_forget()
                self.show_dashboard_home()
                self._try_load_preview()
            else:
                messagebox.showerror("Sign in failed", "Invalid admin username or password.")
        except Error as e:
            messagebox.showerror("Auth error", f"Error accessing admin table: {e}")

    def create_local_admin_prompt(self):
        dlg = tk.Toplevel(self.root); dlg.title("Create Admin"); dlg.transient(self.root); dlg.grab_set()
        ttk.Label(dlg, text="Create Admin User (stored in DB)").grid(row=0, column=0, columnspan=2, pady=8)
        ttk.Label(dlg, text="Username:").grid(row=1, column=0, sticky='e', padx=6, pady=6)
        entry_user = ttk.Entry(dlg); entry_user.grid(row=1, column=1, pady=6)
        ttk.Label(dlg, text="Password:").grid(row=2, column=0, sticky='e', padx=6, pady=6)
        entry_pass = ttk.Entry(dlg, show="*"); entry_pass.grid(row=2, column=1, pady=6)
        def do_create():
            u = entry_user.get().strip(); p = entry_pass.get().strip()
            if not u or not p:
                messagebox.showwarning("Validation", "Username and password required.")
                return
            if not (self.conn and self.cursor):
                # attempt connect using landing DB values
                host = self.host_entry.get().strip(); db_user = self.db_user_entry.get().strip()
                db_pass = self.db_pass_entry.get(); db = self.db_entry.get().strip()
                try:
                    self.conn = mysql.connector.connect(host=host, user=db_user, password=db_pass, database=db)
                    self.cursor = self.conn.cursor()
                except Error as e:
                    messagebox.showerror("DB Connect", f"Could not connect to DB: {e}")
                    return
            try:
                self.cursor.execute("INSERT INTO admins (Username, Password) VALUES (%s, %s)", (u, p))
                self.conn.commit()
                messagebox.showinfo("Created", f"Admin {u} created.")
                dlg.destroy()
            except Error as e:
                messagebox.showerror("Error", f"Could not create admin: {e}")
        ttk.Button(dlg, text="Create", command=do_create).grid(row=3, column=0, columnspan=2, pady=8)

    def list_admins(self):
        if not (self.conn and self.cursor):
            messagebox.showwarning("Not connected", "Connect to DB to list admins.")
            return
        try:
            self.cursor.execute("SELECT AdminID, Username, CreatedAt FROM admins ORDER BY CreatedAt DESC")
            rows = self.cursor.fetchall()
            self.admins_box.delete("1.0", "end")
            for r in rows:
                self.admins_box.insert("end", f"{r[0]}  {r[1]}  {r[2]}\n")
        except Error as e:
            messagebox.showerror("Error", f"Could not list admins: {e}")

    def _try_load_preview(self):
        try:
            self.cursor.execute("SELECT VictimID, Name, City, CampID FROM victim LIMIT 12")
            rows = self.cursor.fetchall()
            for r in self.quick_tree.get_children(): self.quick_tree.delete(r)
            for row in rows: self.quick_tree.insert("", "end", values=row)
        except Exception:
            pass

    def disconnect_db(self):
        if self.conn and getattr(self.conn, "is_connected", lambda: False)():
            try: self.cursor.close()
            except Exception: pass
            try: self.conn.close()
            except Exception: pass
        self.conn = None; self.cursor = None; self.current_user = None
        messagebox.showinfo("Disconnected", "Disconnected from database.")
        self.show_landing()

    # ---------------------
    # INSERT operations for all tables
    # ---------------------
    def insert_victim(self):
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect first.")
            return
        name = self.i_v_name.get().strip()
        if not name:
            messagebox.showwarning("Validation", "Name is required.")
            return
        try:
            q = """INSERT INTO victim (Name, Age, City, State, Contact, CampID) 
                   VALUES (%s, %s, %s, %s, %s, %s)"""
            vals = (
                name,
                int(self.i_v_age.get()) if self.i_v_age.get().strip() else None,
                self.i_v_city.get().strip() or None,
                self.i_v_state.get().strip() or None,
                self.i_v_contact.get().strip() or None,
                int(self.i_v_camp.get()) if self.i_v_camp.get().strip() else None
            )
            self.cursor.execute(q, vals)
            rows_affected = self.cursor.rowcount
            self.conn.commit()
            # Get updated count
            self.cursor.execute("SELECT COUNT(*) FROM victim")
            total_count = self.cursor.fetchone()[0]
            messagebox.showinfo("Success", f"Inserted Victim ID: {self.cursor.lastrowid}\nTotal Victims: {total_count}")
            # Clear fields
            for widget in [self.i_v_name, self.i_v_age, self.i_v_city, self.i_v_state, self.i_v_contact, self.i_v_camp]:
                widget.delete(0, "end")
            # Refresh dashboard and table displays
            self.refresh_after_data_change("victim")
        except Error as e:
            messagebox.showerror("Error", f"Could not insert victim: {e}")

    def insert_relief_camp(self):
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect first.")
            return
        name = self.i_c_name.get().strip()
        location = self.i_c_location.get().strip()
        capacity = self.i_c_capacity.get().strip()
        if not name or not location or not capacity:
            messagebox.showwarning("Validation", "Camp Name, Location, and Capacity are required.")
            return
        try:
            q = """INSERT INTO relief_camp (CampName, Location, Capacity, Contact) 
                   VALUES (%s, %s, %s, %s)"""
            vals = (
                name,
                location,
                int(capacity),
                self.i_c_contact.get().strip() or None
            )
            self.cursor.execute(q, vals)
            self.conn.commit()
            # Get updated count
            self.cursor.execute("SELECT COUNT(*) FROM relief_camp")
            total_count = self.cursor.fetchone()[0]
            messagebox.showinfo("Success", f"Inserted Relief Camp ID: {self.cursor.lastrowid}\nTotal Camps: {total_count}")
            # Clear fields
            for widget in [self.i_c_name, self.i_c_location, self.i_c_capacity, self.i_c_contact]:
                widget.delete(0, "end")
            # Refresh dashboard and table displays
            self.refresh_after_data_change("relief_camp")
        except Error as e:
            messagebox.showerror("Error", f"Could not insert relief camp: {e}")

    def insert_volunteer(self):
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect first.")
            return
        name = self.i_vol_name.get().strip()
        if not name:
            messagebox.showwarning("Validation", "Name is required.")
            return
        try:
            q = """INSERT INTO volunteer (Name, Skills, Phone, CampID, SupervisorID, Availability, Role) 
                   VALUES (%s, %s, %s, %s, %s, %s, %s)"""
            vals = (
                name,
                self.i_vol_skills.get().strip() or None,
                self.i_vol_phone.get().strip() or None,
                int(self.i_vol_camp.get()) if self.i_vol_camp.get().strip() else None,
                int(self.i_vol_supervisor.get()) if self.i_vol_supervisor.get().strip() else None,
                self.i_vol_availability.get(),
                self.i_vol_role.get().strip() or None
            )
            self.cursor.execute(q, vals)
            self.conn.commit()
            # Get updated count
            self.cursor.execute("SELECT COUNT(*) FROM volunteer")
            total_count = self.cursor.fetchone()[0]
            messagebox.showinfo("Success", f"Inserted Volunteer ID: {self.cursor.lastrowid}\nTotal Volunteers: {total_count}")
            # Clear fields
            for widget in [self.i_vol_name, self.i_vol_skills, self.i_vol_phone, self.i_vol_camp, self.i_vol_supervisor, self.i_vol_role]:
                widget.delete(0, "end")
            self.i_vol_availability.set('on-call')
            # Refresh dashboard and table displays
            self.refresh_after_data_change("volunteer")
        except Error as e:
            messagebox.showerror("Error", f"Could not insert volunteer: {e}")

    def insert_donor(self):
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect first.")
            return
        name = self.i_donor_name.get().strip()
        if not name:
            messagebox.showwarning("Validation", "Donor Name is required.")
            return
        try:
            q = """INSERT INTO donor (DonorName, Contact, Email, Address) 
                   VALUES (%s, %s, %s, %s)"""
            vals = (
                name,
                self.i_donor_contact.get().strip() or None,
                self.i_donor_email.get().strip() or None,
                self.i_donor_address.get().strip() or None
            )
            self.cursor.execute(q, vals)
            self.conn.commit()
            # Get updated count
            self.cursor.execute("SELECT COUNT(*) FROM donor")
            total_count = self.cursor.fetchone()[0]
            messagebox.showinfo("Success", f"Inserted Donor ID: {self.cursor.lastrowid}\nTotal Donors: {total_count}")
            # Clear fields
            for widget in [self.i_donor_name, self.i_donor_contact, self.i_donor_email, self.i_donor_address]:
                widget.delete(0, "end")
            # Refresh dashboard and table displays
            self.refresh_after_data_change("donor")
        except Error as e:
            messagebox.showerror("Error", f"Could not insert donor: {e}")

    def insert_donation(self):
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect first.")
            return
        donor_id = self.i_donation_donor.get().strip()
        amount = self.i_donation_amount.get().strip()
        if not donor_id or not amount:
            messagebox.showwarning("Validation", "Donor ID and Amount are required.")
            return
        try:
            q = """INSERT INTO donation (DonorID, Amount, DonationType, Description, AllocatedCampID) 
                   VALUES (%s, %s, %s, %s, %s)"""
            vals = (
                int(donor_id),
                float(amount),
                self.i_donation_type.get(),
                self.i_donation_desc.get().strip() or None,
                int(self.i_donation_camp.get()) if self.i_donation_camp.get().strip() else None
            )
            self.cursor.execute(q, vals)
            self.conn.commit()
            # Get updated count
            self.cursor.execute("SELECT COUNT(*) FROM donation")
            total_count = self.cursor.fetchone()[0]
            messagebox.showinfo("Success", f"Inserted Donation ID: {self.cursor.lastrowid}\nTotal Donations: {total_count}")
            # Clear fields
            for widget in [self.i_donation_donor, self.i_donation_amount, self.i_donation_desc, self.i_donation_camp]:
                widget.delete(0, "end")
            self.i_donation_type.set('cash')
            # Refresh dashboard and table displays
            self.refresh_after_data_change("donation")
        except Error as e:
            messagebox.showerror("Error", f"Could not insert donation: {e}")

    def insert_supply(self):
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect first.")
            return
        item_name = self.i_supply_item.get().strip()
        if not item_name:
            messagebox.showwarning("Validation", "Item Name is required.")
            return
        try:
            q = """INSERT INTO supply (ItemName, Quantity, Unit, CampID) 
                   VALUES (%s, %s, %s, %s)"""
            vals = (
                item_name,
                int(self.i_supply_qty.get()) if self.i_supply_qty.get().strip() else None,
                self.i_supply_unit.get().strip() or None,
                int(self.i_supply_camp.get()) if self.i_supply_camp.get().strip() else None
            )
            self.cursor.execute(q, vals)
            self.conn.commit()
            # Get updated count
            self.cursor.execute("SELECT COUNT(*) FROM supply")
            total_count = self.cursor.fetchone()[0]
            messagebox.showinfo("Success", f"Inserted Supply ID: {self.cursor.lastrowid}\nTotal Supplies: {total_count}")
            # Clear fields
            for widget in [self.i_supply_item, self.i_supply_qty, self.i_supply_camp]:
                widget.delete(0, "end")
            self.i_supply_unit.delete(0, "end")
            self.i_supply_unit.insert(0, "unit")
            # Refresh dashboard and table displays
            self.refresh_after_data_change("supply")
        except Error as e:
            messagebox.showerror("Error", f"Could not insert supply: {e}")

    def insert_medical_history(self):
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect first.")
            return
        victim_id = self.i_med_victim.get().strip()
        cond_num = self.i_med_cond_num.get().strip()
        cond_name = self.i_med_cond_name.get().strip()
        if not victim_id or not cond_num or not cond_name:
            messagebox.showwarning("Validation", "Victim ID, Condition Number, and Condition Name are required.")
            return
        try:
            q = """INSERT INTO medical_history (VictimID, ConditionNumber, ConditionName, DateOfDiagnosis, Notes) 
                   VALUES (%s, %s, %s, %s, %s)"""
            vals = (
                int(victim_id),
                int(cond_num),
                cond_name,
                self.i_med_diagnosis_date.get().strip() or None,
                self.i_med_notes.get().strip() or None
            )
            self.cursor.execute(q, vals)
            self.conn.commit()
            # Get updated count
            self.cursor.execute("SELECT COUNT(*) FROM medical_history")
            total_count = self.cursor.fetchone()[0]
            messagebox.showinfo("Success", f"Inserted Medical History record\nTotal Medical Records: {total_count}")
            # Clear fields
            for widget in [self.i_med_victim, self.i_med_cond_num, self.i_med_cond_name, self.i_med_diagnosis_date, self.i_med_notes]:
                widget.delete(0, "end")
            # Refresh dashboard and table displays
            self.refresh_after_data_change("medical_history")
        except Error as e:
            messagebox.showerror("Error", f"Could not insert medical history: {e}")

    def insert_victim_assignment(self):
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect first.")
            return
        victim_id = self.i_assign_victim.get().strip()
        camp_id = self.i_assign_camp.get().strip()
        if not victim_id or not camp_id:
            messagebox.showwarning("Validation", "Victim ID and Camp ID are required.")
            return
        try:
            q = """INSERT INTO victim_assignment (VictimID, VolunteerID, CampID, Role, Status) 
                   VALUES (%s, %s, %s, %s, %s)"""
            vals = (
                int(victim_id),
                int(self.i_assign_volunteer.get()) if self.i_assign_volunteer.get().strip() else None,
                int(camp_id),
                self.i_assign_role.get().strip() or None,
                self.i_assign_status.get()
            )
            self.cursor.execute(q, vals)
            self.conn.commit()
            # Get updated count
            self.cursor.execute("SELECT COUNT(*) FROM victim_assignment")
            total_count = self.cursor.fetchone()[0]
            messagebox.showinfo("Success", f"Inserted Victim Assignment ID: {self.cursor.lastrowid}\nTotal Assignments: {total_count}")
            # Clear fields
            for widget in [self.i_assign_victim, self.i_assign_volunteer, self.i_assign_camp]:
                widget.delete(0, "end")
            self.i_assign_role.delete(0, "end")
            self.i_assign_role.insert(0, "care")
            self.i_assign_status.set('active')
            # Refresh dashboard and table displays
            self.refresh_after_data_change("victim_assignment")
        except Error as e:
            messagebox.showerror("Error", f"Could not insert victim assignment: {e}")

    def insert_admin_alert(self):
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect first.")
            return
        message_text = self.i_alert_message.get().strip()
        if not message_text:
            messagebox.showwarning("Validation", "Message is required.")
            return
        try:
            q = "INSERT INTO admin_alerts (Message) VALUES (%s)"
            self.cursor.execute(q, (message_text,))
            self.conn.commit()
            # Get updated count
            self.cursor.execute("SELECT COUNT(*) FROM admin_alerts")
            total_count = self.cursor.fetchone()[0]
            messagebox.showinfo("Success", f"Inserted Admin Alert ID: {self.cursor.lastrowid}\nTotal Alerts: {total_count}")
            self.i_alert_message.delete(0, "end")
            # Refresh dashboard and table displays
            self.refresh_after_data_change("admin_alerts")
        except Error as e:
            messagebox.showerror("Error", f"Could not insert admin alert: {e}")

    # ---------------------
    # UPDATE operations
    # ---------------------
    def load_record_for_update(self):
        table = self.update_table_combo.get()
        if not table:
            messagebox.showwarning("Select table", "Choose a table first.")
            return
        
        # Create a dialog to get record ID
        dlg = tk.Toplevel(self.root)
        dlg.title(f"Load Record from {table}")
        dlg.transient(self.root)
        dlg.grab_set()
        
        ttk.Label(dlg, text=f"Enter {table} ID to load:").grid(row=0, column=0, padx=6, pady=6)
        id_entry = ttk.Entry(dlg, width=12)
        id_entry.grid(row=0, column=1, padx=6, pady=6)
        
        def load():
            record_id = id_entry.get().strip()
            if not record_id:
                messagebox.showwarning("Validation", "Please enter a record ID.")
                return
            try:
                self.cursor.execute(f"SELECT * FROM {table} WHERE {table[:-1] if table.endswith('s') else table}ID = %s", (int(record_id),))
                record = self.cursor.fetchone()
                if not record:
                    messagebox.showwarning("Not found", f"No record found with ID {record_id} in {table}.")
                    return
                
                # Get column names
                columns = [desc[0] for desc in self.cursor.description]
                
                # Clear previous form
                for widget in self.update_form_frame.winfo_children():
                    widget.destroy()
                
                # Create update form
                ttk.Label(self.update_form_frame, text=f"Update {table} (ID: {record_id})", font=("Segoe UI", 12, "bold")).pack(anchor='w', pady=(0,10))
                
                form_frame = ttk.Frame(self.update_form_frame)
                form_frame.pack(fill='both', expand=True)
                
                entries = {}
                for i, (col, val) in enumerate(zip(columns, record)):
                    if col.lower().endswith('id') and i == 0:  # Skip primary key
                        continue
                    
                    ttk.Label(form_frame, text=col).grid(row=i, column=0, sticky='e', padx=6, pady=6)
                    entry = ttk.Entry(form_frame, width=30)
                    entry.insert(0, str(val) if val is not None else "")
                    entry.grid(row=i, column=1, padx=6, pady=6, sticky='w')
                    entries[col] = entry
                
                def update_record():
                    try:
                        set_clause = ", ".join([f"{col}=%s" for col in entries.keys()])
                        values = [entry.get().strip() or None for entry in entries.values()]
                        values.append(record_id)  # For WHERE clause
                        
                        query = f"UPDATE {table} SET {set_clause} WHERE {columns[0]} = %s"
                        self.cursor.execute(query, values)
                        rows_affected = self.cursor.rowcount
                        self.conn.commit()
                        # Get updated count
                        self.cursor.execute(f"SELECT COUNT(*) FROM {table}")
                        total_count = self.cursor.fetchone()[0]
                        messagebox.showinfo("Success", f"Updated {table} record ID: {record_id}\nRows affected: {rows_affected}\nTotal records in {table}: {total_count}")
                        dlg.destroy()
                        # Refresh dashboard and table displays
                        self.refresh_after_data_change(table)
                    except Error as e:
                        messagebox.showerror("Error", f"Could not update record: {e}")
                
                ttk.Button(form_frame, text="Update Record", bootstyle="success", command=update_record).grid(row=len(columns), column=0, columnspan=2, pady=12)
                
                dlg.destroy()
                
            except Error as e:
                messagebox.showerror("Error", f"Could not load record: {e}")
        
        ttk.Button(dlg, text="Load", command=load).grid(row=1, column=0, columnspan=2, pady=12)

    # ---------------------
    # DELETE operations
    # ---------------------
    def delete_record(self):
        table = self.delete_table_combo.get()
        record_id = self.delete_id_entry.get().strip()
        
        if not table or not record_id:
            messagebox.showwarning("Validation", "Please select a table and enter a record ID.")
            return
        
        # Confirm deletion
        if not messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete record {record_id} from {table}? This action cannot be undone."):
            return
        
        try:
            # Determine primary key column name
            pk_column = f"{table[:-1]}ID" if table.endswith('s') else f"{table}ID"
            
            # Special case for medical_history which has composite primary key
            if table == 'medical_history':
                # For medical_history, we need both VictimID and ConditionNumber
                parts = record_id.split(',')
                if len(parts) != 2:
                    messagebox.showwarning("Validation", "For medical_history, please provide both VictimID and ConditionNumber separated by comma (e.g., '1,2')")
                    return
                victim_id, cond_num = parts
                self.cursor.execute(f"DELETE FROM {table} WHERE VictimID = %s AND ConditionNumber = %s", (int(victim_id), int(cond_num)))
            else:
                self.cursor.execute(f"DELETE FROM {table} WHERE {pk_column} = %s", (int(record_id),))
            
            rows_affected = self.cursor.rowcount
            self.conn.commit()
            
            if rows_affected > 0:
                # Get updated count
                self.cursor.execute(f"SELECT COUNT(*) FROM {table}")
                total_count = self.cursor.fetchone()[0]
                self.delete_status.config(text=f"Successfully deleted record {record_id} from {table}. Rows affected: {rows_affected}. Total records remaining: {total_count}", foreground="#27ae60")
                messagebox.showinfo("Success", f"Deleted record {record_id} from {table}\nRows affected: {rows_affected}\nTotal records remaining in {table}: {total_count}")
                self.delete_id_entry.delete(0, "end")
                # Refresh dashboard and table displays
                self.refresh_after_data_change(table)
            else:
                self.delete_status.config(text=f"No record found with ID {record_id} in {table}", foreground="#e74c3c")
                messagebox.showwarning("Not Found", f"No record found with ID {record_id} in {table}")
                
        except Error as e:
            self.delete_status.config(text=f"Error deleting record: {e}", foreground="#e74c3c")
            messagebox.showerror("Error", f"Could not delete record: {e}")

    # ---------------------
    # AGGREGATE OPERATIONS
    # ---------------------
    def get_total_donations(self):
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect first.")
            return
        try:
            self.cursor.execute("SELECT SUM(Amount) FROM donation")
            result = self.cursor.fetchone()
            total = result[0] if result[0] else 0
            self.aggregate_result_box.delete("1.0", "end")
            self.aggregate_result_box.insert("1.0", f"SUM: TOTAL DONATIONS\n{'='*40}\n")
            self.aggregate_result_box.insert("end", f"Total Donations Amount: ${total:,.2f}\n\n")
            
            # Also show count of donations
            self.cursor.execute("SELECT COUNT(*) FROM donation")
            count = self.cursor.fetchone()[0]
            self.aggregate_result_box.insert("end", f"Total Number of Donations: {count}\n")
        except Error as e:
            messagebox.showerror("Error", f"Could not get total donations: {e}")

    def get_volunteers_by_camp(self):
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect first.")
            return
        try:
            self.cursor.execute("""
                SELECT rc.CampName, COUNT(v.VolunteerID) as VolunteerCount 
                FROM relief_camp rc 
                LEFT JOIN volunteer v ON rc.CampID = v.CampID 
                GROUP BY rc.CampID, rc.CampName
                ORDER BY VolunteerCount DESC
            """)
            results = self.cursor.fetchall()
            self.aggregate_result_box.delete("1.0", "end")
            self.aggregate_result_box.insert("1.0", f"COUNT: VOLUNTEERS BY CAMP\n{'='*40}\n")
            for camp, count in results:
                self.aggregate_result_box.insert("end", f"{camp}: {count} volunteers\n")
        except Error as e:
            messagebox.showerror("Error", f"Could not get volunteers by camp: {e}")

    def get_victims_by_camp(self):
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect first.")
            return
        try:
            self.cursor.execute("""
                SELECT rc.CampName, COUNT(v.VictimID) as VictimCount 
                FROM relief_camp rc 
                LEFT JOIN victim v ON rc.CampID = v.CampID 
                GROUP BY rc.CampID, rc.CampName
                ORDER BY VictimCount DESC
            """)
            results = self.cursor.fetchall()
            self.aggregate_result_box.delete("1.0", "end")
            self.aggregate_result_box.insert("1.0", f"COUNT: VICTIMS BY CAMP\n{'='*40}\n")
            total = 0
            for camp, count in results:
                self.aggregate_result_box.insert("end", f"{camp}: {count} victims\n")
                total += count
            self.aggregate_result_box.insert("end", f"\nTotal Victims: {total}\n")
        except Error as e:
            messagebox.showerror("Error", f"Could not get victims by camp: {e}")

    def get_camp_capacity_usage(self):
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect first.")
            return
        try:
            self.cursor.execute("""
                SELECT 
                    rc.CampName, 
                    rc.Capacity,
                    COUNT(v.VictimID) as CurrentOccupancy,
                    ROUND((COUNT(v.VictimID) / rc.Capacity * 100), 1) as UsagePercentage
                FROM relief_camp rc 
                LEFT JOIN victim v ON rc.CampID = v.CampID 
                GROUP BY rc.CampID, rc.CampName, rc.Capacity
                ORDER BY UsagePercentage DESC
            """)
            results = self.cursor.fetchall()
            self.aggregate_result_box.delete("1.0", "end")
            self.aggregate_result_box.insert("1.0", f"AVG: CAMP CAPACITY USAGE\n{'='*40}\n")
            for camp, capacity, occupancy, usage in results:
                self.aggregate_result_box.insert("end", f"{camp}: {occupancy}/{capacity} ({usage}% full)\n")
        except Error as e:
            messagebox.showerror("Error", f"Could not get camp capacity usage: {e}")

    def get_top_donors(self):
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect first.")
            return
        try:
            self.cursor.execute("""
                SELECT d.DonorName, SUM(dn.Amount) as TotalDonated
                FROM donor d
                JOIN donation dn ON d.DonorID = dn.DonorID
                GROUP BY d.DonorID, d.DonorName
                ORDER BY TotalDonated DESC
                LIMIT 5
            """)
            results = self.cursor.fetchall()
            self.aggregate_result_box.delete("1.0", "end")
            self.aggregate_result_box.insert("1.0", f"SUM: TOP 5 DONORS\n{'='*40}\n")
            for i, (donor, amount) in enumerate(results, 1):
                self.aggregate_result_box.insert("end", f"{i}. {donor}: ${amount:,.2f}\n")
        except Error as e:
            messagebox.showerror("Error", f"Could not get top donors: {e}")

    def get_supply_summary(self):
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect first.")
            return
        try:
            self.cursor.execute("""
                SELECT 
                    ItemName, 
                    SUM(Quantity) as TotalQuantity,
                    Unit,
                    COUNT(DISTINCT CampID) as Locations
                FROM supply 
                GROUP BY ItemName, Unit
                ORDER BY TotalQuantity DESC
            """)
            results = self.cursor.fetchall()
            self.aggregate_result_box.delete("1.0", "end")
            self.aggregate_result_box.insert("1.0", f"SUM: SUPPLY INVENTORY\n{'='*40}\n")
            for item, qty, unit, locations in results:
                self.aggregate_result_box.insert("end", f"{item}: {qty} {unit} (across {locations} locations)\n")
        except Error as e:
            messagebox.showerror("Error", f"Could not get supply summary: {e}")

    def get_medical_summary(self):
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect first.")
            return
        try:
            self.cursor.execute("""
                SELECT 
                    ConditionName,
                    COUNT(*) as PatientCount
                FROM medical_history 
                GROUP BY ConditionName
                ORDER BY PatientCount DESC
                LIMIT 10
            """)
            results = self.cursor.fetchall()
            self.aggregate_result_box.delete("1.0", "end")
            self.aggregate_result_box.insert("1.0", f"COUNT: TOP 10 MEDICAL CONDITIONS\n{'='*40}\n")
            for condition, count in results:
                self.aggregate_result_box.insert("end", f"{condition}: {count} patients\n")
        except Error as e:
            messagebox.showerror("Error", f"Could not get medical summary: {e}")

    def get_recent_alerts(self):
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect first.")
            return
        try:
            self.cursor.execute("""
                SELECT Message, CreatedAt 
                FROM admin_alerts 
                ORDER BY CreatedAt DESC 
                LIMIT 10
            """)
            results = self.cursor.fetchall()
            self.aggregate_result_box.delete("1.0", "end")
            self.aggregate_result_box.insert("1.0", f"MAX: RECENT ADMIN ALERTS\n{'='*40}\n")
            for message, created in results:
                self.aggregate_result_box.insert("end", f"{created}: {message}\n\n")
        except Error as e:
            messagebox.showerror("Error", f"Could not get recent alerts: {e}")

    def get_donations_by_type(self):
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect first.")
            return
        try:
            self.cursor.execute("""
                SELECT 
                    DonationType,
                    COUNT(*) as Count,
                    SUM(Amount) as TotalAmount
                FROM donation 
                GROUP BY DonationType
                ORDER BY TotalAmount DESC
            """)
            results = self.cursor.fetchall()
            self.aggregate_result_box.delete("1.0", "end")
            self.aggregate_result_box.insert("1.0", f"GROUP BY: DONATIONS BY TYPE\n{'='*40}\n")
            for dtype, count, total in results:
                self.aggregate_result_box.insert("end", f"{dtype}: {count} donations, ${total:,.2f}\n")
        except Error as e:
            messagebox.showerror("Error", f"Could not get donations by type: {e}")

    def get_volunteer_availability(self):
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect first.")
            return
        try:
            self.cursor.execute("""
                SELECT 
                    Availability,
                    COUNT(*) as Count
                FROM volunteer 
                GROUP BY Availability
                ORDER BY Count DESC
            """)
            results = self.cursor.fetchall()
            self.aggregate_result_box.delete("1.0", "end")
            self.aggregate_result_box.insert("1.0", f"GROUP BY: VOLUNTEER AVAILABILITY\n{'='*40}\n")
            total = 0
            for availability, count in results:
                self.aggregate_result_box.insert("end", f"{availability}: {count} volunteers\n")
                total += count
            self.aggregate_result_box.insert("end", f"\nTotal Volunteers: {total}\n")
        except Error as e:
            messagebox.showerror("Error", f"Could not get volunteer availability: {e}")

    def get_assignment_status(self):
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect first.")
            return
        try:
            self.cursor.execute("""
                SELECT 
                    Status,
                    COUNT(*) as Count
                FROM victim_assignment 
                GROUP BY Status
                ORDER BY Count DESC
            """)
            results = self.cursor.fetchall()
            self.aggregate_result_box.delete("1.0", "end")
            self.aggregate_result_box.insert("1.0", f"GROUP BY: ASSIGNMENT STATUS\n{'='*40}\n")
            for status, count in results:
                self.aggregate_result_box.insert("end", f"{status}: {count} assignments\n")
        except Error as e:
            messagebox.showerror("Error", f"Could not get assignment status: {e}")

    def clear_aggregate_results(self):
        self.aggregate_result_box.delete("1.0", "end")

    def get_victims_in_high_capacity_camps(self):
        """Nested query example: Find victims in camps with capacity > 100"""
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect first.")
            return
        try:
            # Nested query: Using subquery in WHERE clause
            self.cursor.execute("""
                SELECT 
                    v.VictimID,
                    v.Name,
                    v.City,
                    v.State,
                    rc.CampName,
                    rc.Capacity,
                    rc.Location
                FROM victim v
                JOIN relief_camp rc ON v.CampID = rc.CampID
                WHERE v.CampID IN (
                    SELECT CampID 
                    FROM relief_camp 
                    WHERE Capacity > 100
                )
                ORDER BY rc.Capacity DESC, v.Name
            """)
            results = self.cursor.fetchall()
            self.aggregate_result_box.delete("1.0", "end")
            self.aggregate_result_box.insert("1.0", f"NESTED QUERY: Victims in High-Capacity Camps (Capacity > 100)\n{'='*60}\n")
            self.aggregate_result_box.insert("end", f"Query uses subquery: WHERE CampID IN (SELECT CampID FROM relief_camp WHERE Capacity > 100)\n\n")
            self.aggregate_result_box.insert("end", f"{'ID':<8} {'Name':<20} {'City':<15} {'State':<12} {'Camp':<20} {'Capacity':<10}\n")
            self.aggregate_result_box.insert("end", "-" * 60 + "\n")
            
            if results:
                for row in results:
                    victim_id, name, city, state, camp_name, capacity, location = row
                    city_str = city or "N/A"
                    state_str = state or "N/A"
                    name_str = name or "N/A"
                    camp_str = camp_name or "N/A"
                    self.aggregate_result_box.insert("end", f"{victim_id:<8} {name_str[:18]:<20} {city_str[:13]:<15} {state_str[:10]:<12} {camp_str[:18]:<20} {capacity:<10}\n")
                self.aggregate_result_box.insert("end", f"\nTotal: {len(results)} victims in high-capacity camps\n")
            else:
                self.aggregate_result_box.insert("end", "No victims found in camps with capacity > 100\n")
        except Error as e:
            messagebox.showerror("Error", f"Could not execute nested query: {e}")

    # ---------------------
    # Basic DB operations (load table)
    # ---------------------
    def load_table_data(self, silent=False):
        if not self.cursor:
            if not silent:
                messagebox.showwarning("Not connected", "Please connect to the database first.")
            return
        table = self.table_combo.get()
        if not table:
            if not silent:
                messagebox.showwarning("Select table", "Choose a table first.")
            return
        try:
            self.cursor.execute(f"SELECT * FROM {table} LIMIT 1000")
            rows = self.cursor.fetchall(); cols = [d[0] for d in self.cursor.description]
            self.main_tree.delete(*self.main_tree.get_children())
            self.main_tree["columns"] = cols
            for c in cols:
                self.main_tree.heading(c, text=c); self.main_tree.column(c, width=140, anchor='w')
            for r in rows: self.main_tree.insert("", "end", values=r)
            self.table_data_cache = rows  # Cache for filtering
            if not silent:
                messagebox.showinfo("Loaded", f"{len(rows)} rows from {table}")
        except Error as e:
            if not silent:
                messagebox.showerror("Error loading", f"{e}")
    
    def filter_table_data(self, event=None):
        """Filter table data based on search query"""
        if not hasattr(self, 'table_data_cache') or not self.table_data_cache:
            return
        query = self.table_search_entry.get().lower()
        self.main_tree.delete(*self.main_tree.get_children())
        if not query:
            # Show all cached data
            for r in self.table_data_cache:
                self.main_tree.insert("", "end", values=r)
        else:
            # Filter cached data
            filtered = [r for r in self.table_data_cache if any(str(v).lower().find(query) >= 0 for v in r)]
            for r in filtered:
                self.main_tree.insert("", "end", values=r)
    
    def clear_search(self):
        """Clear search field and show all data"""
        self.table_search_entry.delete(0, tk.END)
        self.filter_table_data()
    
    def show_search(self):
        """Show global search page"""
        self._show_page("search", title="Global Search")
    
    def show_settings(self):
        """Show settings page"""
        self._show_page("settings", title="Settings")
    
    def update_dashboard_stats(self):
        """Update dashboard statistics"""
        if not self.cursor:
            return
        try:
            # Get camps count
            self.cursor.execute("SELECT COUNT(*) FROM relief_camp")
            camp_count = self.cursor.fetchone()[0]
            self.stat_camp_label.config(text=str(camp_count))
            
            # Get volunteers count
            self.cursor.execute("SELECT COUNT(*) FROM volunteer")
            vol_count = self.cursor.fetchone()[0]
            self.stat_volunteer_label.config(text=str(vol_count))
            
            # Get victims count
            self.cursor.execute("SELECT COUNT(*) FROM victim")
            victim_count = self.cursor.fetchone()[0]
            self.stat_victim_label.config(text=str(victim_count))
            
            # Get donations count
            self.cursor.execute("SELECT COUNT(*) FROM donation")
            donation_count = self.cursor.fetchone()[0]
            self.stat_donation_label.config(text=str(donation_count))
        except Exception as e:
            pass  # Silently fail if tables don't exist yet
    
    def refresh_after_data_change(self, table_name=None):
        """Refresh dashboard stats and reload table data if displayed"""
        # Update dashboard statistics
        self.update_dashboard_stats()
        
        # Reload table data if user is viewing tables page (silently)
        if hasattr(self, 'main_tree') and hasattr(self, 'table_combo') and self.table_combo.get():
            try:
                current_table = self.table_combo.get()
                if not table_name or current_table == table_name:
                    # Reload the currently displayed table silently
                    self.load_table_data(silent=True)
            except Exception:
                pass
        
        # Refresh quick preview tree if on home page
        if hasattr(self, 'quick_tree'):
            try:
                self._try_load_preview()
            except Exception:
                pass
    
    def perform_global_search(self):
        """Perform global search across all tables"""
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect to the database first.")
            return
        
        query = self.global_search_entry.get().strip()
        if not query:
            messagebox.showwarning("Empty query", "Please enter a search term.")
            return
        
        # Clear previous results
        for widget in self.search_results_frame.winfo_children():
            widget.destroy()
        
        tables = ['victim','relief_camp','volunteer','donor','donation','supply','admin_alerts','admins','medical_history','victim_assignment']
        results_found = False
        
        results_text = tk.Text(self.search_results_frame, height=20, font=("Consolas", 10), wrap="word")
        results_text.pack(fill='both', expand=True)
        scrollbar = ttk.Scrollbar(self.search_results_frame, orient="vertical", command=results_text.yview)
        scrollbar.pack(side='right', fill='y')
        results_text.config(yscrollcommand=scrollbar.set)
        
        results_text.insert("end", f"🔍 Search Results for: '{query}'\n")
        results_text.insert("end", "="*60 + "\n\n")
        
        for table in tables:
            try:
                self.cursor.execute(f"SELECT * FROM {table}")
                columns = [d[0] for d in self.cursor.description]
                rows = self.cursor.fetchall()
                
                matching_rows = []
                for row in rows:
                    if any(str(val).lower().find(query.lower()) >= 0 for val in row):
                        matching_rows.append(row)
                
                if matching_rows:
                    results_found = True
                    results_text.insert("end", f"📋 Table: {table.upper()} ({len(matching_rows)} matches)\n")
                    results_text.insert("end", "-"*60 + "\n")
                    for row in matching_rows[:10]:  # Limit to 10 per table
                        results_text.insert("end", f"{dict(zip(columns, row))}\n")
                    results_text.insert("end", "\n")
            except Exception:
                continue
        
        if not results_found:
            results_text.insert("end", "No results found.\n")
        
        results_text.config(state='disabled')
    
    def clear_global_search(self):
        """Clear global search"""
        self.global_search_entry.delete(0, tk.END)
        for widget in self.search_results_frame.winfo_children():
            widget.destroy()
    
    def change_theme(self):
        """Change application theme"""
        new_theme = self.theme_var.get()
        self.style = tb.Style(theme=new_theme)
        messagebox.showinfo("Theme Changed", f"Theme changed to {new_theme}. Please restart to see full changes.")
    
    def browse_backup_path(self):
        """Browse for backup directory"""
        path = filedialog.askdirectory(title="Select Backup Directory")
        if path:
            self.backup_path_var.set(path)
    
    def backup_database(self):
        """Backup database"""
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect to the database first.")
            return
        
        backup_dir = self.backup_path_var.get()
        os.makedirs(backup_dir, exist_ok=True)
        
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = os.path.join(backup_dir, f"disaster_relief_backup_{timestamp}.sql")
        
        try:
            # Get database name
            self.cursor.execute("SELECT DATABASE()")
            db_name = self.cursor.fetchone()[0]
            
            # Simple backup - export table structures and data
            with open(backup_file, 'w', encoding='utf-8') as f:
                f.write(f"-- Disaster Relief Database Backup\n")
                f.write(f"-- Created: {datetime.now()}\n")
                f.write(f"-- Database: {db_name}\n\n")
                
                tables = ['victim','relief_camp','volunteer','donor','donation','supply','admin_alerts','admins','medical_history','victim_assignment']
                for table in tables:
                    try:
                        self.cursor.execute(f"SELECT * FROM {table}")
                        rows = self.cursor.fetchall()
                        columns = [d[0] for d in self.cursor.description]
                        
                        if rows:
                            f.write(f"\n-- Table: {table}\n")
                            f.write(f"INSERT INTO {table} ({', '.join(columns)}) VALUES\n")
                            values = []
                            for row in rows:
                                row_str = "(" + ", ".join(f"'{str(v).replace(chr(39), chr(39)+chr(39))}'" if v is not None else "NULL" for v in row) + ")"
                                values.append(row_str)
                            f.write(",\n".join(values) + ";\n\n")
                    except Exception:
                        continue
            
            messagebox.showinfo("Backup Complete", f"Database backed up to:\n{backup_file}")
        except Exception as e:
            messagebox.showerror("Backup Failed", f"Error: {str(e)}")
    
    def restore_database(self):
        """Restore database from backup"""
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect to the database first.")
            return
        
        backup_file = filedialog.askopenfilename(
            title="Select Backup File",
            filetypes=[("SQL files", "*.sql"), ("All files", "*.*")]
        )
        
        if not backup_file:
            return
        
        if messagebox.askyesno("Confirm Restore", "This will replace current data. Continue?"):
            try:
                with open(backup_file, 'r', encoding='utf-8') as f:
                    sql = f.read()
                    # Execute backup SQL
                    for statement in sql.split(';'):
                        if statement.strip():
                            try:
                                self.cursor.execute(statement)
                            except Exception:
                                continue
                    self.conn.commit()
                    messagebox.showinfo("Restore Complete", "Database restored successfully!")
            except Exception as e:
                messagebox.showerror("Restore Failed", f"Error: {str(e)}")

    # ---------------------
    # Assets upload
    # ---------------------
    def upload_asset(self, base_name):
        path = filedialog.askopenfilename(title="Select image", filetypes=[("Image files","*.png;*.jpg;*.jpeg;*.bmp;*.gif")])
        if not path:
            return
        # keep original extension
        _, ext = os.path.splitext(path)
        dest = os.path.join(ASSETS_DIR, base_name + ext.lower())
        try:
            shutil.copy(path, dest)
            messagebox.showinfo("Uploaded", f"Replaced {base_name}{ext} successfully.")
            # refresh either sidebar or landing depending on what was uploaded
            if base_name == "logo":
                self._build_sidebar()
            elif base_name == "banner":
                self._build_landing()
            # no rebuild for card placeholder necessary
        except Exception as e:
            messagebox.showerror("Upload Error", f"Could not upload: {e}")

    # ---------------------
    # Reports / charts / export
    # ---------------------
    def show_camp_occupancy_chart(self):
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect first.")
            return
        try:
            q = """
            SELECT rc.CampName, rc.Capacity, COUNT(v.VictimID) as CurrentOccupancy
            FROM relief_camp rc
            LEFT JOIN victim v ON rc.CampID = v.CampID
            GROUP BY rc.CampID, rc.CampName, rc.Capacity
            ORDER BY CurrentOccupancy DESC
            """
            self.cursor.execute(q); rows = self.cursor.fetchall()
            names = [r[0] for r in rows]; occ = [r[2] for r in rows]; cap = [r[1] for r in rows]
            fig, ax = plt.subplots(figsize=(6,3))
            ax.bar(names, occ, label='Occupancy')
            ax.plot(names, cap, marker='o', linestyle='--', label='Capacity')
            ax.set_xticklabels(names, rotation=45, ha='right')
            ax.set_ylabel('People'); ax.set_title('Camp Occupancy'); ax.legend()
            self._embed_chart(fig)
            text = "Camp Occupancy Report\n\n"
            for r in rows: text += f"{r[0]:<40} Occupancy: {r[2]:<4} / Capacity: {r[1]}\n"
            self.reports_box.delete("1.0","end"); self.reports_box.insert("1.0", text)
        except Error as e:
            messagebox.showerror("Error", f"Could not generate chart: {e}")

    def show_volunteer_breakdown_chart(self):
        if not self.cursor:
            messagebox.showwarning("Not connected", "Please connect first.")
            return
        try:
            q = "SELECT Availability, COUNT(*) FROM volunteer GROUP BY Availability"
            self.cursor.execute(q); rows = self.cursor.fetchall()
            labels = [r[0] for r in rows]; vals = [r[1] for r in rows]
            fig, ax = plt.subplots(figsize=(5,4))
            ax.pie(vals, labels=labels, autopct='%1.1f%%', startangle=90)
            ax.set_title('Volunteer Availability Breakdown')
            self._embed_chart(fig)
            text = "Volunteer Breakdown\n\n"
            for r in rows: text += f"{r[0]:<20} {r[1]} volunteers\n"
            self.reports_box.delete("1.0","end"); self.reports_box.insert("1.0", text)
        except Error as e:
            messagebox.showerror("Error", f"Could not generate chart: {e}")

    def _embed_chart(self, fig):
        for w in self.chart_area.winfo_children(): w.destroy()
        canvas = FigureCanvasTkAgg(fig, master=self.chart_area)
        canvas.draw()
        widget = canvas.get_tk_widget()
        widget.pack(fill='both', expand=True)
        plt.close(fig)

    def export_report_excel(self):
        text = self.reports_box.get("1.0","end-1c").strip()
        if not text:
            messagebox.showwarning("No report", "Generate a report first.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel files","*.xlsx")])
        if not path:
            return
        lines = text.splitlines()
        rows = []
        for line in lines:
            parts = [p for p in [s.strip() for s in line.split("  ")] if p]
            rows.append(parts)
        try:
            df = pd.DataFrame(rows)
            df.to_excel(path, index=False, header=False)
            messagebox.showinfo("Exported", f"Report exported to {path}")
        except Exception as e:
            messagebox.showerror("Export Error", f"Could not export: {e}")

    def export_report_pdf(self):
        if not REPORTLAB_AVAILABLE:
            messagebox.showerror("PDF not available", "reportlab not installed. Install: pip install reportlab")
            return
        text = self.reports_box.get("1.0","end-1c").strip()
        if not text:
            messagebox.showwarning("No report", "Generate a report first.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF files","*.pdf")])
        if not path:
            return
        try:
            c = pdfcanvas.Canvas(path, pagesize=letter)
            w, h = letter
            lines = text.splitlines()
            y = h - 40
            for line in lines:
                c.setFont("Helvetica", 10)
                c.drawString(30, y, line[:120])
                y -= 14
                if y < 40:
                    c.showPage(); y = h - 40
            c.save()
            messagebox.showinfo("Exported", f"PDF exported to {path}")
        except Exception as e:
            messagebox.showerror("PDF Error", f"Could not export PDF: {e}")


def main():
    root = tb.Window(themename="flatly")
    app = ModernApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()