#!/usr/bin/env python3
"""
CopyArena Windows Client
Secure MT5 to Web Integration Client

This replaces the MT5 EA with a secure Windows application that:
1. Connects to MT5 using MetaTrader5 Python library
2. Authenticates with CopyArena web platform using user credentials
3. Sends trading data securely with user verification
4. Provides real-time status and logging
"""

import sys
import os
import json
import time
import threading
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import MetaTrader5 as mt5
from datetime import datetime
import websocket
import tkinter as tk
from tkinter import messagebox, simpledialog
import customtkinter as ctk
from tkinter import scrolledtext
import logging
import hashlib
from dataclasses import dataclass
from typing import Optional, Dict, List

# Enhanced imports for professional client
import keyring
from cryptography.fernet import Fernet
import pystray
from PIL import Image, ImageDraw, ImageFont
from plyer import notification
import base64
import io

def generate_copy_hash(master_name: str, master_ticket: str, open_time: str) -> str:
    """Generate unique hash for copy trade tracking"""
    hash_input = f"{master_name}_{master_ticket}_{open_time}"
    return hashlib.sha256(hash_input.encode()).hexdigest()

class SecureCredentialManager:
    """Secure credential storage using system keyring"""
    
    def __init__(self, app_name: str = "CopyArenaClient"):
        self.app_name = app_name
        self.encryption_key = self._get_or_create_encryption_key()
        self.fernet = Fernet(self.encryption_key)
    
    def _get_or_create_encryption_key(self) -> bytes:
        """Get or create encryption key from system keyring"""
        try:
            key_str = keyring.get_password(self.app_name, "encryption_key")
            if key_str:
                return key_str.encode()
            else:
                # Create new key
                key = Fernet.generate_key()
                keyring.set_password(self.app_name, "encryption_key", key.decode())
                return key
        except Exception:
            # Fallback to file-based key (less secure but works)
            key_file = "copyarena_client.key"
            if os.path.exists(key_file):
                with open(key_file, 'rb') as f:
                    return f.read()
            else:
                key = Fernet.generate_key()
                with open(key_file, 'wb') as f:
                    f.write(key)
                return key
    
    def save_credentials(self, username: str, password: str, mt5_login: str, mt5_password: str, mt5_server: str):
        """Save credentials securely"""
        try:
            creds = {
                'username': username,
                'password': password,
                'mt5_login': mt5_login,
                'mt5_password': mt5_password,
                'mt5_server': mt5_server
            }
            encrypted_data = self.fernet.encrypt(json.dumps(creds).encode())
            keyring.set_password(self.app_name, "user_credentials", base64.b64encode(encrypted_data).decode())
            return True
        except Exception as e:
            print(f"Failed to save credentials: {e}")
            return False
    
    def load_credentials(self) -> Optional[Dict]:
        """Load credentials securely"""
        try:
            encrypted_data_b64 = keyring.get_password(self.app_name, "user_credentials")
            if encrypted_data_b64:
                encrypted_data = base64.b64decode(encrypted_data_b64.encode())
                decrypted_data = self.fernet.decrypt(encrypted_data)
                return json.loads(decrypted_data.decode())
            return None
        except Exception as e:
            print(f"Failed to load credentials: {e}")
            return None
    
    def clear_credentials(self):
        """Clear stored credentials"""
        try:
            keyring.delete_password(self.app_name, "user_credentials")
            return True
        except Exception:
            return False

class SystemTrayManager:
    """System tray functionality"""
    
    def __init__(self, client_app):
        self.client_app = client_app
        self.tray_icon = None
        self.icon_image = self._create_icon()
    
    def _create_icon(self):
        """Create system tray icon"""
        # Create a simple icon programmatically
        size = (64, 64)
        image = Image.new('RGBA', size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        
        # Draw a simple circular icon with "CA" text
        draw.ellipse([8, 8, 56, 56], fill=(34, 139, 34), outline=(0, 100, 0), width=2)
        
        try:
            # Try to use a font
            font = ImageFont.truetype("arial.ttf", 16)
        except:
            font = ImageFont.load_default()
        
        # Draw "CA" text
        draw.text((22, 24), "CA", fill="white", font=font)
        
        return image
    
    def create_tray_menu(self):
        """Create system tray menu"""
        menu_items = [
            pystray.MenuItem("Show", self.show_window, default=True),
            pystray.MenuItem("Hide", self.hide_window),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Connect", self.client_app.connect_all, enabled=lambda item: not self.client_app.is_running),
            pystray.MenuItem("Disconnect", self.client_app.disconnect_all, enabled=lambda item: self.client_app.is_running),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Exit", self.quit_application)
        ]
        return pystray.Menu(*menu_items)
    
    def show_window(self, icon=None, item=None):
        """Show main window"""
        self.client_app.root.deiconify()
        self.client_app.root.lift()
        self.client_app.root.focus_force()
    
    def hide_window(self, icon=None, item=None):
        """Hide main window"""
        self.client_app.root.withdraw()
    
    def quit_application(self, icon=None, item=None):
        """Quit application completely"""
        if self.tray_icon:
            self.tray_icon.stop()
        self.client_app.disconnect_all()
        self.client_app.root.quit()
    
    def start_tray(self):
        """Start system tray in background thread"""
        self.tray_icon = pystray.Icon(
            "CopyArena Client",
            icon=self.icon_image,
            menu=self.create_tray_menu()
        )
        
        # Run in separate thread
        tray_thread = threading.Thread(target=self.tray_icon.run, daemon=True)
        tray_thread.start()
        
        return self.tray_icon

# Configure logging with UTF-8 encoding
import sys
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('copyarena_client.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Set console to UTF-8 if on Windows
if sys.platform == 'win32':
    try:
        import codecs
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        # Fallback for older Python versions
        pass

@dataclass
class ClientConfig:
    """Client configuration"""
    server_url: str = "http://localhost:8002"  # Default to local development
    username: str = ""
    password: str = ""
    mt5_login: int = 0
    mt5_password: str = ""
    mt5_server: str = ""
    update_interval: int = 1
    auto_connect: bool = False
    auto_reconnect: bool = True
    minimize_to_tray: bool = True
    secure_storage: bool = True
    notifications: bool = True
    log_level: str = "INFO"

class CopyArenaClient:
    """Main CopyArena Windows Client"""
    
    def __init__(self):
        self.config = ClientConfig()
        self.api_token = None  # JWT token for web API
        self.api_key = None    # User's API key for MT5 data
        self.user_id = None
        self.username = None
        self.is_running = False
        self.mt5_connected = False
        self.web_connected = False
        self.manual_disconnect = False  # Track if user manually disconnected
        
        # Enhanced managers
        self.credential_manager = SecureCredentialManager()
        self.tray_manager = None  # Initialize after GUI setup
        
        # Threading
        self.update_thread = None
        self.reconnect_thread = None
        self.stop_event = threading.Event()
        
        # Auto-reconnect settings
        self.reconnect_attempts = 0
        self.max_reconnect_attempts = 10
        self.reconnect_delay = 5  # seconds
        
        # Data caches for change detection
        self.last_account_hash = ""
        self.last_positions_hash = ""
        self.last_orders_hash = ""
        
        # HTTP session for connection reuse
        self.session = requests.Session()
        # Add retry strategy
        retry_strategy = Retry(
            total=3,
            backoff_factor=0.5,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        adapter = HTTPAdapter(
            max_retries=retry_strategy,
            pool_connections=5,  # Number of connection pools to cache
            pool_maxsize=10,     # Maximum number of connections in the pool
        )
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        
        # WebSocket for receiving trade commands
        self.ws_thread = None
        self.websocket = None
        
        # Initialize GUI
        self.setup_gui()
        self.load_config()
        
        # Initialize system tray
        if self.config.minimize_to_tray:
            self.tray_manager = SystemTrayManager(self)
            self.tray_manager.start_tray()
        
    def setup_gui(self):
        """Setup the modern dark theme GUI interface"""
        # Set CustomTkinter appearance mode and color theme
        ctk.set_appearance_mode("dark")  # Dark theme
        ctk.set_default_color_theme("blue")  # Blue accent color
        
        self.root = ctk.CTk()
        self.root.title("🔗 CopyArena Professional Client v2.0")
        self.root.geometry("1000x800")
        self.root.resizable(True, True)
        
        # Set window icon
        try:
            self.root.iconbitmap(default=self._create_window_icon())
        except:
            pass  # Ignore icon errors
        
        # Configure modern dark theme colors
        self.colors = {
            'bg_primary': '#1a1a1a',      # Dark background
            'bg_secondary': '#2d2d2d',    # Card backgrounds  
            'bg_tertiary': '#3d3d3d',     # Button backgrounds
            'accent': '#4a9eff',          # Blue accent
            'success': '#00d4aa',         # Green success
            'warning': '#ffb800',         # Orange warning
            'error': '#ff6b6b',           # Red error
            'text_primary': '#ffffff',    # White text
            'text_secondary': '#b0b0b0',  # Gray text
        }
        
        # Handle window close event (minimize to tray instead of closing)
        self.root.protocol("WM_DELETE_WINDOW", self._on_window_close)
        
        # Handle minimize event
        self.root.bind("<Unmap>", self._on_window_minimize)
        
        # Create main layout with connection status header
        self.setup_modern_layout()
        
        # Setup compatibility for old UI references
        self.setup_compatibility_attributes()
    
    def setup_modern_layout(self):
        """Setup modern dark theme layout with connection status"""
        # Main container
        main_container = ctk.CTkFrame(self.root, fg_color="transparent")
        main_container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Header with connection status cards
        self.create_connection_status_header(main_container)
        
        # Main content area with tabs
        self.create_modern_tabs(main_container)
        
        # Status bar at bottom
        self.create_modern_status_bar()
    
    def create_connection_status_header(self, parent):
        """Create modern connection status header with cards"""
        header_frame = ctk.CTkFrame(parent, height=120, fg_color=self.colors['bg_secondary'])
        header_frame.pack(fill='x', pady=(0, 20))
        header_frame.pack_propagate(False)
        
        # Title section
        title_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_frame.pack(fill='x', padx=20, pady=10)
        
        title_label = ctk.CTkLabel(title_frame, text="🔗 CopyArena Professional Client", 
                                  font=ctk.CTkFont(size=24, weight="bold"),
                                  text_color=self.colors['text_primary'])
        title_label.pack(side='left')
        
        version_label = ctk.CTkLabel(title_frame, text="v2.0", 
                                    font=ctk.CTkFont(size=14),
                                    text_color=self.colors['text_secondary'])
        version_label.pack(side='right')
        
        # Connection status cards
        status_cards_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        status_cards_frame.pack(fill='x', padx=20, pady=(0, 10))
        
        # Server connection card
        self.server_status_frame = ctk.CTkFrame(status_cards_frame, height=60, fg_color=self.colors['bg_tertiary'])
        self.server_status_frame.pack(side='left', fill='both', expand=True, padx=(0, 10))
        self.server_status_frame.pack_propagate(False)
        
        self.server_status_indicator = ctk.CTkLabel(self.server_status_frame, text="●", 
                                                   font=ctk.CTkFont(size=20),
                                                   text_color=self.colors['error'])
        self.server_status_indicator.pack(side='left', padx=15, pady=15)
        
        server_info_frame = ctk.CTkFrame(self.server_status_frame, fg_color="transparent")
        server_info_frame.pack(side='left', fill='both', expand=True, pady=10)
        
        self.server_status_label = ctk.CTkLabel(server_info_frame, text="Server Connection", 
                                               font=ctk.CTkFont(size=14, weight="bold"),
                                               text_color=self.colors['text_primary'])
        self.server_status_label.pack(anchor='w')
        
        self.server_status_detail = ctk.CTkLabel(server_info_frame, text="Disconnected", 
                                                font=ctk.CTkFont(size=12),
                                                text_color=self.colors['text_secondary'])
        self.server_status_detail.pack(anchor='w')
        
        # MT5 connection card
        self.mt5_status_frame = ctk.CTkFrame(status_cards_frame, height=60, fg_color=self.colors['bg_tertiary'])
        self.mt5_status_frame.pack(side='left', fill='both', expand=True, padx=(5, 10))
        self.mt5_status_frame.pack_propagate(False)
        
        self.mt5_status_indicator = ctk.CTkLabel(self.mt5_status_frame, text="●", 
                                                font=ctk.CTkFont(size=20),
                                                text_color=self.colors['error'])
        self.mt5_status_indicator.pack(side='left', padx=15, pady=15)
        
        mt5_info_frame = ctk.CTkFrame(self.mt5_status_frame, fg_color="transparent")
        mt5_info_frame.pack(side='left', fill='both', expand=True, pady=10)
        
        self.mt5_status_label = ctk.CTkLabel(mt5_info_frame, text="MetaTrader 5", 
                                            font=ctk.CTkFont(size=14, weight="bold"),
                                            text_color=self.colors['text_primary'])
        self.mt5_status_label.pack(anchor='w')
        
        self.mt5_status_detail = ctk.CTkLabel(mt5_info_frame, text="Disconnected", 
                                             font=ctk.CTkFont(size=12),
                                             text_color=self.colors['text_secondary'])
        self.mt5_status_detail.pack(anchor='w')
        
        # Masters connection card
        self.masters_status_frame = ctk.CTkFrame(status_cards_frame, height=60, fg_color=self.colors['bg_tertiary'])
        self.masters_status_frame.pack(side='right', fill='both', expand=True, padx=(5, 0))
        self.masters_status_frame.pack_propagate(False)
        
        self.masters_status_indicator = ctk.CTkLabel(self.masters_status_frame, text="●", 
                                                    font=ctk.CTkFont(size=20),
                                                    text_color=self.colors['warning'])
        self.masters_status_indicator.pack(side='left', padx=15, pady=15)
        
        masters_info_frame = ctk.CTkFrame(self.masters_status_frame, fg_color="transparent")
        masters_info_frame.pack(side='left', fill='both', expand=True, pady=10)
        
        self.masters_status_label = ctk.CTkLabel(masters_info_frame, text="Following Masters", 
                                                font=ctk.CTkFont(size=14, weight="bold"),
                                                text_color=self.colors['text_primary'])
        self.masters_status_label.pack(anchor='w')
        
        self.masters_status_detail = ctk.CTkLabel(masters_info_frame, text="0 Connected", 
                                                 font=ctk.CTkFont(size=12),
                                                 text_color=self.colors['text_secondary'])
        self.masters_status_detail.pack(anchor='w')
    
    def create_modern_tabs(self, parent):
        """Create modern tabbed interface"""
        # Tab container
        tab_container = ctk.CTkFrame(parent, fg_color="transparent")
        tab_container.pack(fill='both', expand=True)
        
        # Create tabview
        self.notebook = ctk.CTkTabview(tab_container, height=400)
        self.notebook.pack(fill='both', expand=True)
        
        # Add tabs with modern styling
        self.notebook.add("🔗 Connection")
        self.notebook.add("📊 Dashboard") 
        self.notebook.add("📋 Logs")
        self.notebook.add("⚙️ Settings")
        
        # Configure tabs  
        self.create_modern_connection_tab()
        self.create_modern_dashboard_tab()
        self.create_modern_logs_tab()
        self.create_modern_settings_tab()
    
    def create_modern_connection_tab(self):
        """Create modern connection tab with dark theme"""
        conn_frame = self.notebook.tab("🔗 Connection")
        
        # Scroll frame for content
        scroll_frame = ctk.CTkScrollableFrame(conn_frame)
        scroll_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Server configuration section
        server_section = ctk.CTkFrame(scroll_frame, fg_color=self.colors['bg_secondary'])
        server_section.pack(fill='x', pady=(0, 15))
        
        server_title = ctk.CTkLabel(server_section, text="🌐 Server Configuration", 
                                   font=ctk.CTkFont(size=16, weight="bold"),
                                   text_color=self.colors['text_primary'])
        server_title.pack(anchor='w', padx=20, pady=(15, 10))
        
        # Server entry
        server_label = ctk.CTkLabel(server_section, text="Server URL:", 
                                   font=ctk.CTkFont(size=12),
                                   text_color=self.colors['text_secondary'])
        server_label.pack(anchor='w', padx=20)
        
        self.server_entry = ctk.CTkEntry(server_section, placeholder_text="http://localhost:8002",
                                        font=ctk.CTkFont(size=12), height=35, width=400)
        self.server_entry.pack(anchor='w', padx=20, pady=(5, 15))
        
        # Authentication section
        auth_section = ctk.CTkFrame(scroll_frame, fg_color=self.colors['bg_secondary'])
        auth_section.pack(fill='x', pady=(0, 15))
        
        auth_title = ctk.CTkLabel(auth_section, text="🔐 Authentication", 
                                 font=ctk.CTkFont(size=16, weight="bold"),
                                 text_color=self.colors['text_primary'])
        auth_title.pack(anchor='w', padx=20, pady=(15, 10))
        
        # Username
        username_label = ctk.CTkLabel(auth_section, text="Username:", 
                                     font=ctk.CTkFont(size=12),
                                     text_color=self.colors['text_secondary'])
        username_label.pack(anchor='w', padx=20)
        
        self.username_entry = ctk.CTkEntry(auth_section, placeholder_text="Enter username",
                                          font=ctk.CTkFont(size=12), height=35, width=400)
        self.username_entry.pack(anchor='w', padx=20, pady=(5, 10))
        
        # Password
        password_label = ctk.CTkLabel(auth_section, text="Password:", 
                                     font=ctk.CTkFont(size=12),
                                     text_color=self.colors['text_secondary'])
        password_label.pack(anchor='w', padx=20)
        
        self.password_entry = ctk.CTkEntry(auth_section, placeholder_text="Enter password", show="*",
                                          font=ctk.CTkFont(size=12), height=35, width=400)
        self.password_entry.pack(anchor='w', padx=20, pady=(5, 15))
        
        # Connection buttons
        button_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        button_frame.pack(fill='x', pady=10)
        
        self.connect_btn = ctk.CTkButton(button_frame, text="🔗 Connect All", 
                                        command=self.connect_all, 
                                        font=ctk.CTkFont(size=14, weight="bold"),
                                        height=40, width=150,
                                        fg_color=self.colors['accent'],
                                        hover_color=self.colors['success'])
        self.connect_btn.pack(side='left', padx=(0, 10))
        
        self.disconnect_btn = ctk.CTkButton(button_frame, text="❌ Disconnect All", 
                                           command=self.disconnect_all,
                                           font=ctk.CTkFont(size=14, weight="bold"),
                                           height=40, width=150,
                                           fg_color=self.colors['error'],
                                           hover_color="#ff5252")
        self.disconnect_btn.pack(side='left', padx=(0, 10))
        
        # Credential management
        cred_frame = ctk.CTkFrame(button_frame, fg_color="transparent")
        cred_frame.pack(side='right')
        
        save_cred_btn = ctk.CTkButton(cred_frame, text="💾 Save", 
                                     command=self._save_credentials_secure,
                                     font=ctk.CTkFont(size=12),
                                     height=35, width=80,
                                     fg_color=self.colors['bg_tertiary'])
        save_cred_btn.pack(side='left', padx=2)
        
        load_cred_btn = ctk.CTkButton(cred_frame, text="📂 Load", 
                                     command=self._load_credentials_secure,
                                     font=ctk.CTkFont(size=12),
                                     height=35, width=80,
                                     fg_color=self.colors['bg_tertiary'])
        load_cred_btn.pack(side='left', padx=2)
    
    def create_modern_dashboard_tab(self):
        """Create modern dashboard tab"""
        dashboard_frame = self.notebook.tab("📊 Dashboard")
        
        # Add dashboard content with metrics cards
        metrics_frame = ctk.CTkFrame(dashboard_frame, fg_color="transparent")
        metrics_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Placeholder for dashboard content
        placeholder = ctk.CTkLabel(metrics_frame, text="📊 Trading Dashboard\n\nPosition metrics and performance data will be displayed here",
                                  font=ctk.CTkFont(size=16),
                                  text_color=self.colors['text_secondary'])
        placeholder.pack(expand=True)
    
    def create_modern_logs_tab(self):
        """Create modern logs tab"""
        logs_frame = self.notebook.tab("📋 Logs")
        
        # Create logs text area with modern scrollbar
        self.log_text = ctk.CTkTextbox(logs_frame, font=ctk.CTkFont(family="Consolas", size=11),
                                       text_color=self.colors['text_primary'],
                                       fg_color=self.colors['bg_primary'])
        self.log_text.pack(fill='both', expand=True, padx=10, pady=10)
    
    def create_modern_settings_tab(self):
        """Create modern settings tab"""
        settings_frame = self.notebook.tab("⚙️ Settings")
        
        # Scroll frame for settings
        scroll_frame = ctk.CTkScrollableFrame(settings_frame)
        scroll_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Settings placeholder
        placeholder = ctk.CTkLabel(scroll_frame, text="⚙️ Application Settings\n\nConfiguration options will be displayed here",
                                  font=ctk.CTkFont(size=16),
                                  text_color=self.colors['text_secondary'])
        placeholder.pack(expand=True)
    
    def update_connection_status(self, connection_type: str, connected: bool, detail: str = ""):
        """Update connection status indicators"""
        try:
            if connection_type == "server":
                if connected:
                    self.server_status_indicator.configure(text_color=self.colors['success'])
                    self.server_status_detail.configure(text=detail or "Connected")
                else:
                    self.server_status_indicator.configure(text_color=self.colors['error'])
                    self.server_status_detail.configure(text=detail or "Disconnected")
            
            elif connection_type == "mt5":
                if connected:
                    self.mt5_status_indicator.configure(text_color=self.colors['success'])
                    self.mt5_status_detail.configure(text=detail or "Connected")
                else:
                    self.mt5_status_indicator.configure(text_color=self.colors['error'])
                    self.mt5_status_detail.configure(text=detail or "Disconnected")
            
            elif connection_type == "masters":
                if connected:
                    self.masters_status_indicator.configure(text_color=self.colors['success'])
                    self.masters_status_detail.configure(text=detail or "Following Active")
                else:
                    self.masters_status_indicator.configure(text_color=self.colors['warning'])
                    self.masters_status_detail.configure(text=detail or "No Active Masters")
                    
        except Exception as e:
            print(f"Error updating connection status: {e}")
    
    def update_master_count(self, count: int):
        """Update the count of connected masters"""
        try:
            if count > 0:
                self.masters_status_detail.configure(text=f"{count} Active")
                self.masters_status_indicator.configure(text_color=self.colors['success'])
            else:
                self.masters_status_detail.configure(text="0 Connected")
                self.masters_status_indicator.configure(text_color=self.colors['warning'])
        except Exception as e:
            print(f"Error updating master count: {e}")
    
    def setup_compatibility_attributes(self):
        """Setup compatibility attributes for old UI references"""
        # Create dummy objects to prevent errors during transition
        try:
            # Compatibility for old widget references
            class DummyEntry:
                def __init__(self):
                    self._value = ""
                def get(self): return self._value
                def delete(self, start, end): self._value = ""
                def insert(self, index, text): self._value = text
                def config(self, **kwargs): pass
                def configure(self, **kwargs): pass
            
            class DummyWidget:
                def config(self, **kwargs): pass
                def configure(self, **kwargs): pass
            
            class DummyStringVar:
                def __init__(self, value=""):
                    self._value = value
                def get(self): return self._value
                def set(self, value): self._value = str(value)
            
            class DummyTree:
                def __init__(self):
                    self._items = []
                def get_children(self): return self._items
                def delete(self, item): pass
                def insert(self, parent, index, **kwargs): pass
            
            # Add missing MT5 entry widgets that aren't in modern UI
            if not hasattr(self, 'mt5_login_entry') or self.mt5_login_entry is None:
                self.mt5_login_entry = DummyEntry()
            if not hasattr(self, 'mt5_password_entry') or self.mt5_password_entry is None:
                self.mt5_password_entry = DummyEntry()
            if not hasattr(self, 'mt5_server_entry') or self.mt5_server_entry is None:
                self.mt5_server_entry = DummyEntry()
            
            # Add old button/status references - these use configure, not config
            class DummyCtk:
                def configure(self, **kwargs): pass
                def config(self, **kwargs): pass  # For backward compatibility
            
            if not hasattr(self, 'connect_btn') or self.connect_btn is None:
                self.connect_btn = DummyCtk()
            if not hasattr(self, 'disconnect_btn') or self.disconnect_btn is None:
                self.disconnect_btn = DummyCtk()
            if not hasattr(self, 'connection_status') or self.connection_status is None:
                self.connection_status = DummyCtk()
            if not hasattr(self, 'log_stats') or self.log_stats is None:
                self.log_stats = DummyCtk()
            
            # Add missing tree widgets from old UI
            if not hasattr(self, 'account_tree') or self.account_tree is None:
                self.account_tree = DummyTree()
            if not hasattr(self, 'positions_tree') or self.positions_tree is None:
                self.positions_tree = DummyTree()
            if not hasattr(self, 'orders_tree') or self.orders_tree is None:
                self.orders_tree = DummyTree()
            
            # Add missing status variables from old UI
            if not hasattr(self, 'web_status_var') or self.web_status_var is None:
                self.web_status_var = DummyStringVar("❌ Disconnected")
            if not hasattr(self, 'mt5_status_var') or self.mt5_status_var is None:
                self.mt5_status_var = DummyStringVar("❌ Disconnected") 
            if not hasattr(self, 'sync_status_var') or self.sync_status_var is None:
                self.sync_status_var = DummyStringVar("⏸️ Stopped")
            
            # Add missing configuration variables
            if not hasattr(self, 'interval_var') or self.interval_var is None:
                self.interval_var = DummyStringVar("3")  # Default 3 seconds
            if not hasattr(self, 'auto_connect_var') or self.auto_connect_var is None:
                self.auto_connect_var = DummyStringVar("False")
            if not hasattr(self, 'status_var') or self.status_var is None:
                self.status_var = DummyStringVar("Ready")
        except Exception as e:
            print(f"Compatibility setup error: {e}")
    
    def create_modern_status_bar(self):
        """Create modern status bar"""
        status_frame = ctk.CTkFrame(self.root, height=40, fg_color=self.colors['bg_secondary'])
        status_frame.pack(side='bottom', fill='x', padx=20, pady=(0, 20))
        status_frame.pack_propagate(False)
        
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        
        self.status_bar = ctk.CTkLabel(status_frame, textvariable=self.status_var,
                                      font=ctk.CTkFont(size=12),
                                      text_color=self.colors['text_secondary'])
        self.status_bar.pack(side='left', padx=15, pady=10)
        
        # Connection count indicators
        self.connection_count_label = ctk.CTkLabel(status_frame, text="Active: 0",
                                                  font=ctk.CTkFont(size=12),
                                                  text_color=self.colors['text_secondary'])
        self.connection_count_label.pack(side='right', padx=15, pady=10)
    
    def _create_window_icon(self):
        """Create window icon (returns None if creation fails)"""
        try:
            # This is a placeholder - in a real implementation you'd create an .ico file
            return None
        except:
            return None
    
    def _on_window_close(self):
        """Handle window close event"""
        if self.config.minimize_to_tray and self.tray_manager:
            self.root.withdraw()  # Hide window instead of closing
            self._show_notification("CopyArena Client", "Application minimized to system tray")
        else:
            self.disconnect_all()
            self.root.quit()
    
    def _on_window_minimize(self, event=None):
        """Handle window minimize event"""
        if self.config.minimize_to_tray and self.tray_manager and event.widget == self.root:
            # Delay hiding to avoid conflicts
            self.root.after(100, lambda: self.root.withdraw())
    
    def _show_notification(self, title: str, message: str):
        """Show system notification"""
        if self.config.notifications:
            try:
                notification.notify(
                    title=title,
                    message=message,
                    app_name="CopyArena Client",
                    timeout=3
                )
            except Exception:
                pass  # Notifications not available on this system
        
    # OLD UI FUNCTIONS REMOVED - NOW USING MODERN CUSTOMTKINTER UI
    
    def _save_credentials_secure(self):
        """Save credentials using secure storage"""
        try:
            success = self.credential_manager.save_credentials(
                username=self.username_entry.get(),
                password=self.password_entry.get(),
                mt5_login=self.mt5_login_entry.get(),
                mt5_password=self.mt5_password_entry.get(),
                mt5_server=self.mt5_server_entry.get()
            )
            if success:
                self.log_message("✅ Credentials saved securely!", "INFO")
                self._show_notification("Security", "Credentials saved securely")
                messagebox.showinfo("Success", "Credentials saved securely to system keyring!")
            else:
                self.log_message("❌ Failed to save credentials securely", "ERROR")
                messagebox.showerror("Error", "Failed to save credentials securely")
        except Exception as e:
            self.log_message(f"❌ Error saving credentials: {e}", "ERROR")
            messagebox.showerror("Error", f"Error saving credentials: {e}")
    
    def _load_credentials_secure(self):
        """Load credentials from secure storage"""
        try:
            creds = self.credential_manager.load_credentials()
            if creds:
                self.username_entry.delete(0, tk.END)
                self.username_entry.insert(0, creds.get('username', ''))
                
                self.password_entry.delete(0, tk.END)
                self.password_entry.insert(0, creds.get('password', ''))
                
                self.mt5_login_entry.delete(0, tk.END)
                self.mt5_login_entry.insert(0, creds.get('mt5_login', ''))
                
                self.mt5_password_entry.delete(0, tk.END)
                self.mt5_password_entry.insert(0, creds.get('mt5_password', ''))
                
                self.mt5_server_entry.delete(0, tk.END)
                self.mt5_server_entry.insert(0, creds.get('mt5_server', ''))
                
                self.log_message("✅ Credentials loaded securely!", "INFO")
                self._show_notification("Security", "Credentials loaded from secure storage")
                messagebox.showinfo("Success", "Credentials loaded from secure storage!")
            else:
                self.log_message("⚠️ No saved credentials found", "WARNING")
                messagebox.showwarning("No Credentials", "No saved credentials found")
        except Exception as e:
            self.log_message(f"❌ Error loading credentials: {e}", "ERROR")
            messagebox.showerror("Error", f"Error loading credentials: {e}")
    
    def _clear_credentials_secure(self):
        """Clear saved credentials"""
        try:
            if messagebox.askyesno("Confirm", "Are you sure you want to clear saved credentials?"):
                success = self.credential_manager.clear_credentials()
                if success:
                    self.log_message("✅ Credentials cleared securely!", "INFO")
                    self._show_notification("Security", "Saved credentials cleared")
                    messagebox.showinfo("Success", "Saved credentials cleared!")
                else:
                    messagebox.showwarning("Warning", "No credentials were found to clear")
        except Exception as e:
            self.log_message(f"❌ Error clearing credentials: {e}", "ERROR")
            messagebox.showerror("Error", f"Error clearing credentials: {e}")
    
    def _connect_with_auto_reconnect(self):
        """Connect with auto-reconnect enabled"""
        self.manual_disconnect = False
        self.connect_all()
    
    def _manual_disconnect(self):
        """Manual disconnect - disables auto-reconnect"""
        self.manual_disconnect = True
        self.disconnect_all()
        
    # OLD create_status_tab REMOVED - NOW USING MODERN UI
        
    # OLD create_logs_tab, _filter_logs, _copy_selected_logs, _find_in_logs, and create_settings_tab REMOVED
    # NOW USING MODERN CUSTOMTKINTER UI
        
    def log_message(self, message: str, level: str = "INFO"):
        """Add enhanced message to log display with icons and colors"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Map level to icons
        level_icons = {
            "ERROR": "❌",
            "WARNING": "⚠️", 
            "INFO": "ℹ️",
            "SUCCESS": "✅",
            "DEBUG": "🔍"
        }
        
        icon = level_icons.get(level, "📝")
        log_entry = f"[{timestamp}] {icon} {level}: {message}\n"
        
        # Insert with color formatting (CTkTextbox)
        try:
            self.log_text.insert(tk.END, log_entry)
            # Auto-scroll to bottom
            self.log_text.see(tk.END)
        except Exception as e:
            # Fallback to print if UI not ready
            print(log_entry.strip())
        
        # Update log counters
        if hasattr(self, 'log_counts'):
            self.log_counts[level] = self.log_counts.get(level, 0) + 1
            total_logs = sum(self.log_counts.values())
            
            # Update statistics display
            if hasattr(self, 'log_stats'):
                stats_text = f"📊 Logs: {total_logs} | Errors: {self.log_counts.get('ERROR', 0)} | Warnings: {self.log_counts.get('WARNING', 0)}"
                self.log_stats.configure(text=stats_text)
        
        # Also log to file
        if level == "ERROR":
            logger.error(message)
        elif level == "WARNING":
            logger.warning(message)
        elif level == "DEBUG":
            logger.debug(message)
        else:
            logger.info(message)
            
    def clear_logs(self):
        """Clear log display"""
        self.log_text.delete(1.0, tk.END)
        
    def save_logs(self):
        """Save logs to file"""
        try:
            with open(f"copyarena_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt", 'w') as f:
                f.write(self.log_text.get(1.0, tk.END))
            messagebox.showinfo("Success", "Logs saved successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save logs: {e}")
            
    def load_config(self):
        """Load configuration from file"""
        try:
            if os.path.exists('copyarena_config.json'):
                with open('copyarena_config.json', 'r') as f:
                    config_data = json.load(f)
                    
                self.config.server_url = config_data.get('server_url', self.config.server_url)
                self.config.username = config_data.get('username', '')
                self.config.mt5_login = config_data.get('mt5_login', 0)
                self.config.mt5_server = config_data.get('mt5_server', '')
                self.config.update_interval = config_data.get('update_interval', 3)
                self.config.auto_connect = config_data.get('auto_connect', False)
                
                # Update GUI
                self.server_entry.delete(0, tk.END)
                self.server_entry.insert(0, self.config.server_url)
                self.username_entry.insert(0, self.config.username)
                self.mt5_login_entry.insert(0, str(self.config.mt5_login) if self.config.mt5_login else '')
                self.mt5_server_entry.insert(0, self.config.mt5_server)
                
        except Exception as e:
            self.log_message(f"Failed to load config: {e}", "WARNING")
            
    def save_config(self):
        """Save configuration to file"""
        try:
            config_data = {
                'server_url': self.server_entry.get(),
                'username': self.username_entry.get(),
                'mt5_login': int(self.mt5_login_entry.get()) if self.mt5_login_entry.get() else 0,
                'mt5_server': self.mt5_server_entry.get(),
                'update_interval': self.interval_var.get(),
                'auto_connect': self.auto_connect_var.get()
            }
            
            with open('copyarena_config.json', 'w') as f:
                json.dump(config_data, f, indent=2)
                
            self.log_message("Configuration saved successfully!")
            messagebox.showinfo("Success", "Configuration saved!")
            
        except Exception as e:
            self.log_message(f"Failed to save config: {e}", "ERROR")
            messagebox.showerror("Error", f"Failed to save config: {e}")
            
    def authenticate_web(self) -> bool:
        """Authenticate with CopyArena web platform"""
        try:
            server_url = self.server_entry.get().rstrip('/')
            username = self.username_entry.get()
            password = self.password_entry.get()
            
            if not all([server_url, username, password]):
                self.log_message("Missing web credentials", "ERROR")
                return False
                
            self.log_message(f"Attempting to connect to: {server_url}")
            self.log_message(f"Using email: {username}")
            
            # Login request
            login_data = {
                "email": username,
                "password": password
            }
            
            response = self.session.post(f"{server_url}/api/auth/login", json=login_data, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                self.api_token = data.get('token')
                self.user_id = data['user']['id']
                self.username = data['user']['username']
                self.api_key = data['user']['api_key']  # Get the actual API key for MT5 data
                
                self.web_connected = True
                self.web_status_var.set("✅ Connected")
                self.log_message(f"Web authentication successful for user: {self.username}")
                self.log_message(f"API Key retrieved: {self.api_key[:20]}... (Length: {len(self.api_key)})")
                
                # Start WebSocket for receiving trade commands
                self.start_websocket_connection()
                return True
            elif response.status_code == 401:
                self.log_message("Authentication failed: Invalid email or password", "ERROR")
                return False
            else:
                self.log_message(f"Web authentication failed (HTTP {response.status_code}): {response.text}", "ERROR")
                return False
                
        except requests.exceptions.ConnectionError:
            self.log_message(f"Connection error: Cannot reach server at {server_url}", "ERROR")
            self.log_message("Make sure the CopyArena backend is running and accessible", "ERROR")
            return False
        except requests.exceptions.Timeout:
            self.log_message(f"Timeout error: Server at {server_url} is not responding", "ERROR")
            return False
        except Exception as e:
            self.log_message(f"Web authentication error: {e}", "ERROR")
            return False
            
    def connect_mt5(self) -> bool:
        """Connect to MetaTrader 5"""
        try:
            if not mt5.initialize():
                self.log_message("Failed to initialize MT5", "ERROR")
                return False
                
            login = int(self.mt5_login_entry.get()) if self.mt5_login_entry.get() else None
            password = self.mt5_password_entry.get()
            server = self.mt5_server_entry.get()
            
            if login and password and server:
                if not mt5.login(login, password=password, server=server):
                    self.log_message(f"Failed to login to MT5: {mt5.last_error()}", "ERROR")
                    return False
                    
            account_info = mt5.account_info()
            if account_info is None:
                self.log_message("Failed to get MT5 account info", "ERROR")
                return False
                
            self.mt5_connected = True
            self.mt5_status_var.set("✅ Connected")
            self.log_message(f"MT5 connected successfully - Account: {account_info.login}")
            self.update_account_display(account_info)
            return True
            
        except Exception as e:
            self.log_message(f"MT5 connection error: {e}", "ERROR")
            return False
            
    def update_account_display(self, account_info):
        """Update account information display"""
        # Clear existing items
        for item in self.account_tree.get_children():
            self.account_tree.delete(item)
            
        # Add account information
        if account_info:
            self.account_tree.insert('', 'end', text='Login', values=(account_info.login,))
            self.account_tree.insert('', 'end', text='Server', values=(account_info.server,))
            self.account_tree.insert('', 'end', text='Name', values=(account_info.name,))
            self.account_tree.insert('', 'end', text='Company', values=(account_info.company,))
            self.account_tree.insert('', 'end', text='Currency', values=(account_info.currency,))
            self.account_tree.insert('', 'end', text='Balance', values=(f"{account_info.balance:.2f}",))
            self.account_tree.insert('', 'end', text='Equity', values=(f"{account_info.equity:.2f}",))
            self.account_tree.insert('', 'end', text='Margin', values=(f"{account_info.margin:.2f}",))
            self.account_tree.insert('', 'end', text='Free Margin', values=(f"{account_info.margin_free:.2f}",))
            self.account_tree.insert('', 'end', text='Margin Level', values=(f"{account_info.margin_level:.2f}%" if account_info.margin_level else "N/A",))
            
    def connect_all(self):
        """Connect to both web platform and MT5 with enhanced error handling"""
        self.log_message("🚀 Starting connection process...", "INFO")
        
        # Reset reconnect attempts on successful manual connection
        if not self.manual_disconnect:
            self.reconnect_attempts = 0
        
        try:
            # Authenticate with web platform
            if not self.authenticate_web():
                self.log_message("❌ Failed to authenticate with web platform", "ERROR")
                if not self.manual_disconnect:
                    self._schedule_reconnect("Web authentication failed")
                return False
                
            # Connect to MT5
            if not self.connect_mt5():
                self.log_message("❌ Failed to connect to MetaTrader 5", "ERROR")
                if not self.manual_disconnect:
                    self._schedule_reconnect("MT5 connection failed")
                return False
                
            # Start data sync
            self.start_data_sync()
            
            # Update UI
            self.connect_btn.configure(state='disabled')
            self.disconnect_btn.configure(state='normal')
            self.status_var.set("🟢 Connected - Syncing Data")
            self.connection_status.configure(text="🟢 Connected", style='Success.TLabel')
            
            # Update connection indicators
            self.update_connection_status("server", True, "Connected")
            self.update_connection_status("mt5", True, "Connected")
            
            self.log_message("✅ All connections established successfully!", "SUCCESS")
            self._show_notification("CopyArena Client", "Successfully connected to all services")
            
            # Reset reconnect attempts on successful connection
            self.reconnect_attempts = 0
            return True
            
        except Exception as e:
            self.log_message(f"❌ Connection error: {e}", "ERROR")
            if not self.manual_disconnect:
                self._schedule_reconnect(f"Connection error: {e}")
            return False
        
    def disconnect_all(self):
        """Disconnect from all services with enhanced handling"""
        self.log_message("🔌 Disconnecting from all services...", "INFO")
        
        # Stop auto-reconnect if it's running
        self.stop_event.set()
        
        # Stop data sync
        self.stop_data_sync()
        
        # Disconnect MT5
        if self.mt5_connected:
            mt5.shutdown()
            self.mt5_connected = False
            self.mt5_status_var.set("❌ Disconnected")
            self.log_message("📊 MT5 disconnected", "INFO")
            
        # Disconnect web
        self.web_connected = False
        self.web_status_var.set("❌ Disconnected")
        self.sync_status_var.set("⏸️ Stopped")
        
        # Update UI
        self.connect_btn.configure(state='normal')
        self.disconnect_btn.configure(state='disabled')
        self.status_var.set("🔴 Disconnected")
        self.connection_status.configure(text="🔴 Disconnected", style='Error.TLabel')
        
        # Update connection indicators
        self.update_connection_status("server", False, "Disconnected")
        self.update_connection_status("mt5", False, "Disconnected")
        self.update_connection_status("masters", False, "0 Connected")
        
        self.log_message("✅ All connections closed", "INFO")
        
        # Close HTTP session
        if hasattr(self, 'session'):
            self.session.close()
            self.log_message("🌐 HTTP session closed", "INFO")
        
        # Show notification if not manual disconnect
        if not self.manual_disconnect:
            self._show_notification("CopyArena Client", "Connection lost - attempting to reconnect...")
    
    def _schedule_reconnect(self, reason: str):
        """Schedule automatic reconnection"""
        if self.manual_disconnect or not self.config.auto_reconnect:
            return
            
        if self.reconnect_attempts >= self.max_reconnect_attempts:
            self.log_message(f"❌ Max reconnect attempts ({self.max_reconnect_attempts}) reached. Auto-reconnect disabled.", "ERROR")
            self._show_notification("CopyArena Client", "Auto-reconnect failed - manual intervention required")
            return
        
        self.reconnect_attempts += 1
        delay = min(self.reconnect_delay * self.reconnect_attempts, 60)  # Max 60 seconds delay
        
        self.log_message(f"⏱️ Scheduling reconnect attempt {self.reconnect_attempts}/{self.max_reconnect_attempts} in {delay} seconds. Reason: {reason}", "WARNING")
        
        # Cancel any existing reconnect thread
        if self.reconnect_thread and self.reconnect_thread.is_alive():
            return
        
        # Start new reconnect thread
        self.reconnect_thread = threading.Thread(target=self._auto_reconnect_worker, args=(delay,), daemon=True)
        self.reconnect_thread.start()
    
    def _auto_reconnect_worker(self, delay: int):
        """Worker thread for auto-reconnection"""
        try:
            # Wait for delay period
            for i in range(delay):
                if self.stop_event.is_set() or self.manual_disconnect:
                    return
                time.sleep(1)
                
                # Update status during countdown
                remaining = delay - i
                self.root.after(0, lambda r=remaining: self.status_var.set(f"🔄 Reconnecting in {r}s..."))
            
            # Attempt reconnection
            if not self.stop_event.is_set() and not self.manual_disconnect:
                self.log_message(f"🔄 Auto-reconnect attempt {self.reconnect_attempts}/{self.max_reconnect_attempts}", "INFO")
                self.root.after(0, self.connect_all)
                
        except Exception as e:
            self.log_message(f"❌ Auto-reconnect error: {e}", "ERROR")
        
    def start_data_sync(self):
        """Start the data synchronization thread"""
        if not self.is_running:
            self.is_running = True
            self.stop_event.clear()
            self.update_thread = threading.Thread(target=self.data_sync_loop, daemon=True)
            self.update_thread.start()
            self.sync_status_var.set("🔄 Running")
            self.log_message("Data synchronization started")
            
    def stop_data_sync(self):
        """Stop the data synchronization thread"""
        if self.is_running:
            self.is_running = False
            self.stop_event.set()
            if self.update_thread:
                self.update_thread.join(timeout=5)
            self.sync_status_var.set("⏸️ Stopped")
            self.log_message("Data synchronization stopped")
            
    def data_sync_loop(self):
        """Main data synchronization loop"""
        while self.is_running and not self.stop_event.is_set():
            try:
                if self.web_connected and self.mt5_connected:
                    self.sync_account_data()
                    self.sync_positions_data()
                    self.sync_orders_data()
                    
                # Wait for next iteration
                interval = float(self.interval_var.get()) if self.interval_var.get().replace('.', '').isdigit() else 3.0
                self.stop_event.wait(interval)
                
            except Exception as e:
                self.log_message(f"Data sync error: {e}", "ERROR")
                self.stop_event.wait(5)  # Wait 5 seconds on error
                
    def sync_account_data(self):
        """Sync account information"""
        try:
            account_info = mt5.account_info()
            if account_info is None:
                return
                
            # Create account data
            account_data = {
                "balance": account_info.balance,
                "equity": account_info.equity,
                "margin": account_info.margin,
                "free_margin": account_info.margin_free,
                "margin_level": account_info.margin_level,
                "profit": account_info.profit,
                "credit": account_info.credit,
                "leverage": account_info.leverage,
                "company": account_info.company,
                "name": account_info.name,
                "server": account_info.server,
                "currency": account_info.currency,
                "trade_allowed": True,
                "trade_expert": True
            }
            
            # Check if data changed
            data_hash = hashlib.md5(str(sorted(account_data.items())).encode()).hexdigest()
            if data_hash != self.last_account_hash:
                self.send_data_to_server("account_update", account_data)
                self.last_account_hash = data_hash
                
                # Update display
                self.root.after(0, lambda: self.update_account_display(account_info))
                
        except Exception as e:
            self.log_message(f"Account sync error: {e}", "ERROR")
            
    def get_market_status(self):
        """Check if the market is open for major symbols"""
        try:
            if not self.mt5_connected:
                return False
                
            # Check multiple major symbols to determine market status
            test_symbols = ["EURUSD", "GBPUSD", "USDJPY", "USDCHF", "AUDUSD"]
            
            for symbol in test_symbols:
                symbol_info = mt5.symbol_info(symbol)
                if symbol_info is not None:
                    # Check if symbol is tradeable (market is open)
                    if symbol_info.trade_mode == mt5.SYMBOL_TRADE_MODE_FULL:
                        # Double-check with tick data - ensure it's recent (within last hour)
                        tick = mt5.symbol_info_tick(symbol)
                        if tick is not None and tick.time > 0:
                            current_time = time.time()
                            # If tick is recent (within last hour), market is likely open
                            if (current_time - tick.time) < 3600:
                                return True
                            
            return False
            
        except Exception as e:
            self.log_message(f"Failed to check market status: {e}", "ERROR")
            return False
    
    def sync_positions_data(self):
        """Sync open positions with market status"""
        try:
            # Get market status first
            market_open = self.get_market_status()
            
            positions = mt5.positions_get()
            if positions is None:
                positions = []
                
            positions_data = []
            for pos in positions:
                position_data = {
                    "ticket": pos.ticket,
                    "symbol": pos.symbol,
                    "type": "buy" if pos.type == 0 else "sell",
                    "volume": pos.volume,
                    "open_price": pos.price_open,
                    "current_price": pos.price_current,
                    "sl": pos.sl,
                    "tp": pos.tp,
                    "profit": pos.profit,
                    "swap": pos.swap,
                    "commission": getattr(pos, 'commission', 0.0),  # Safe access with default
                    "magic": pos.magic,
                    "identifier": pos.identifier,
                    "comment": pos.comment,
                    "time": int(pos.time),
                    "time_update": int(pos.time_update) if pos.time_update else None
                }
                positions_data.append(position_data)
            
            # Create payload with market status and metadata
            payload = {
                "positions": positions_data,
                "market_open": market_open,
                "total_positions": len(positions_data),
                "timestamp": time.time()
            }
            
            # Log market status for debugging
            market_status = "🟢 OPEN" if market_open else "🔴 CLOSED"
            self.log_message(f"📊 Market: {market_status} | Positions: {len(positions_data)}")
            
            # Check if data changed
            data_hash = hashlib.md5(str(sorted(positions_data, key=lambda x: x['ticket'])).encode()).hexdigest()
            if data_hash != self.last_positions_hash:
                self.send_data_to_server("positions_update", payload)
                self.last_positions_hash = data_hash
                
        except Exception as e:
            self.log_message(f"Positions sync error: {e}", "ERROR")
            
    def sync_orders_data(self):
        """Sync pending orders"""
        try:
            orders = mt5.orders_get()
            if orders is None:
                orders = []
                
            orders_data = []
            for order in orders:
                order_data = {
                    "ticket": order.ticket,
                    "symbol": order.symbol,
                    "type": "buy_limit" if order.type == 2 else "sell_limit" if order.type == 3 else 
                           "buy_stop" if order.type == 4 else "sell_stop" if order.type == 5 else "unknown",
                    "volume": order.volume_initial,
                    "price_open": order.price_open,
                    "sl": order.sl,
                    "tp": order.tp,
                    "magic": order.magic,
                    "comment": order.comment,
                    "time_setup": int(order.time_setup),
                    "time_expiration": int(order.time_expiration) if order.time_expiration else None
                }
                orders_data.append(order_data)
                
            # Check if data changed
            data_hash = hashlib.md5(str(sorted(orders_data, key=lambda x: x['ticket'])).encode()).hexdigest()
            if data_hash != self.last_orders_hash:
                self.send_data_to_server("orders_update", orders_data)
                self.last_orders_hash = data_hash
                
        except Exception as e:
            self.log_message(f"Orders sync error: {e}", "ERROR")
    
    # === TRADE EXECUTION FUNCTIONS ===
    
    def ensure_symbol_ready(self, symbol: str) -> bool:
        try:
            info = mt5.symbol_info(symbol)
            if info is None:
                self.log_message(f"❌ Unknown symbol: {symbol}", "ERROR")
                return False
            if not info.visible:
                if not mt5.symbol_select(symbol, True):
                    self.log_message(f"❌ Failed to select symbol: {symbol}", "ERROR")
                    return False
            tick = mt5.symbol_info_tick(symbol)
            if tick is None:
                self.log_message(f"❌ No tick data for symbol: {symbol}", "ERROR")
                return False
            return True
        except Exception as e:
            self.log_message(f"❌ ensure_symbol_ready error: {e}", "ERROR")
            return False

    def execute_buy_order(self, symbol: str, volume: float, price: float = None, sl: float = None, tp: float = None, comment: str = "CopyTrade"):
        """Execute a BUY order on MT5"""
        try:
            if not self.mt5_connected:
                self.log_message("❌ Cannot execute buy order: MT5 not connected", "ERROR")
                return False
            if not self.ensure_symbol_ready(symbol):
                return False
                
            # Prepare order request
            tick = mt5.symbol_info_tick(symbol)
            exec_price = tick.ask if price is None and tick else price
            if exec_price is None:
                self.log_message(f"❌ No exec price for BUY {symbol}", "ERROR")
                return False
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": volume,
                "type": mt5.ORDER_TYPE_BUY,
                "price": exec_price,
                "comment": comment,
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }
            
            # Only add SL and TP if they are not None
            if sl is not None and sl > 0:
                request["sl"] = sl
            if tp is not None and tp > 0:
                request["tp"] = tp
            
            # Send the order
            result = mt5.order_send(request)
            
            if result is None:
                self.log_message(f"❌ Buy order failed: {mt5.last_error()}", "ERROR")
                return False
            if getattr(result, 'retcode', None) != mt5.TRADE_RETCODE_DONE:
                self.log_message(f"❌ Buy order failed: {result.comment} (Code: {result.retcode})", "ERROR")
                return False
            
            self.log_message(f"✅ BUY order executed: {symbol} {volume} lots, Ticket: {result.order}")
            return result.order
            
        except Exception as e:
            self.log_message(f"❌ Buy order error: {e}", "ERROR")
            return False
    
    def execute_sell_order(self, symbol: str, volume: float, price: float = None, sl: float = None, tp: float = None, comment: str = "CopyTrade"):
        """Execute a SELL order on MT5"""
        try:
            if not self.mt5_connected:
                self.log_message("❌ Cannot execute sell order: MT5 not connected", "ERROR")
                return False
            if not self.ensure_symbol_ready(symbol):
                return False
                
            # Prepare order request
            tick = mt5.symbol_info_tick(symbol)
            exec_price = tick.bid if price is None and tick else price
            if exec_price is None:
                self.log_message(f"❌ No exec price for SELL {symbol}", "ERROR")
                return False
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": volume,
                "type": mt5.ORDER_TYPE_SELL,
                "price": exec_price,
                "comment": comment,
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }
            
            # Only add SL and TP if they are not None
            if sl is not None and sl > 0:
                request["sl"] = sl
            if tp is not None and tp > 0:
                request["tp"] = tp
            
            # Send the order
            result = mt5.order_send(request)
            
            if result is None:
                self.log_message(f"❌ Sell order failed: {mt5.last_error()}", "ERROR")
                return False
            if getattr(result, 'retcode', None) != mt5.TRADE_RETCODE_DONE:
                self.log_message(f"❌ Sell order failed: {result.comment} (Code: {result.retcode})", "ERROR")
                return False
            
            self.log_message(f"✅ SELL order executed: {symbol} {volume} lots, Ticket: {result.order}")
            return result.order
            
        except Exception as e:
            self.log_message(f"❌ Sell order error: {e}", "ERROR")
            return False
    
    def close_position(self, ticket: int, volume: float = None):
        """Close a position by ticket"""
        try:
            if not self.mt5_connected:
                self.log_message("❌ Cannot close position: MT5 not connected", "ERROR")
                return False
            
            self.log_message(f"🔍 DEBUG: Looking for position with ticket: {ticket}")
            
            # Get position info
            position = mt5.positions_get(ticket=ticket)
            if not position:
                self.log_message(f"❌ Position {ticket} not found", "ERROR")
                
                # 🔍 DEBUG: Show all current positions to help debug
                all_positions = mt5.positions_get()
                if all_positions:
                    self.log_message(f"🔍 DEBUG: Current positions: {[p.ticket for p in all_positions]}")
                else:
                    self.log_message(f"🔍 DEBUG: No positions currently open")
                return False
                
            position = position[0]
            close_volume = volume if volume else position.volume
            
            self.log_message(f"🔍 DEBUG: Found position - Symbol: {position.symbol}, Volume: {position.volume}, Type: {position.type}")
            
            # Determine close order type (opposite of position type)
            close_type = mt5.ORDER_TYPE_SELL if position.type == 0 else mt5.ORDER_TYPE_BUY
            close_price = mt5.symbol_info_tick(position.symbol).bid if position.type == 0 else mt5.symbol_info_tick(position.symbol).ask
            
            # Prepare close request
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": position.symbol,
                "volume": close_volume,
                "type": close_type,
                "position": ticket,
                "price": close_price,
                "comment": "CopyTrade Close",
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }
            
            # Send close order
            result = mt5.order_send(request)
            
            if result.retcode != mt5.TRADE_RETCODE_DONE:
                self.log_message(f"❌ Close position failed: {result.comment} (Code: {result.retcode})", "ERROR")
                return False
            
            self.log_message(f"✅ Position CLOSED: {ticket} ({close_volume} lots)")
            return True
            
        except Exception as e:
            self.log_message(f"❌ Close position error: {e}", "ERROR")
            return False
    
    # === WEBSOCKET COMMAND HANDLING ===
    
    def start_websocket_connection(self):
        """Start WebSocket connection for receiving trade commands"""
        if not self.user_id or not self.api_token:
            self.log_message("❌ Cannot start WebSocket: Missing authentication", "ERROR")
            return
            
        try:
            server_url = self.server_entry.get().replace("http://", "").replace("https://", "").rstrip('/')
            ws_url = f"ws://{server_url}/ws/client/{self.user_id}"
            
            self.log_message(f"🔌 Connecting to WebSocket: {ws_url}")
            
            # Create WebSocket connection
            self.websocket = websocket.WebSocketApp(
                ws_url,
                header={"Authorization": f"Bearer {self.api_token}"},
                on_message=self.on_websocket_message,
                on_error=self.on_websocket_error,
                on_close=self.on_websocket_close,
                on_open=self.on_websocket_open
            )
            
            # Start WebSocket in separate thread
            self.ws_thread = threading.Thread(target=self.websocket.run_forever, daemon=True)
            self.ws_thread.start()
            
        except Exception as e:
            self.log_message(f"❌ WebSocket connection error: {e}", "ERROR")
    
    def reconnect_websocket(self):
        """Reconnect WebSocket after disconnection"""
        try:
            if not self.manual_disconnect and self.web_connected:
                self.log_message("🔄 Attempting WebSocket reconnection...", "INFO")
                self.start_websocket_connection()
        except Exception as e:
            self.log_message(f"❌ WebSocket reconnection error: {e}", "ERROR")
    
    def on_websocket_open(self, ws):
        """WebSocket connection opened"""
        self.log_message("✅ WebSocket connected - Ready to receive trade commands")
        
        # Send full position sync when WebSocket reconnects (important for server restart scenarios)
        if self.mt5_connected:
            self.log_message("🔄 Sending full position sync after WebSocket reconnection...")
            self.root.after(1000, self.send_full_position_sync)  # Delay to ensure connection is stable
    
    def on_websocket_message(self, ws, message):
        """Handle incoming WebSocket messages (trade commands)"""
        try:
            data = json.loads(message)
            command_type = data.get("type")
            payload = data.get("data", {})
            
            self.log_message(f"📨 Received command: {command_type}")
            
            if command_type == "execute_trade":
                self.handle_trade_command(payload)
            elif command_type == "close_trade":
                self.handle_close_command(payload)
            elif command_type == "modify_trade":
                self.handle_modify_command(payload)
            elif command_type == "sync_request":
                self.handle_sync_request(payload)
            else:
                self.log_message(f"❓ Unknown command type: {command_type}", "WARNING")
                
        except json.JSONDecodeError:
            self.log_message(f"❌ Invalid WebSocket message format: {message}", "ERROR")
        except Exception as e:
            self.log_message(f"❌ WebSocket message error: {e}", "ERROR")
    
    def handle_trade_command(self, payload):
        """Execute a trade order from copy trading"""
        try:
            symbol = payload.get("symbol")
            trade_type = payload.get("type")  # "buy" or "sell"
            volume = payload.get("volume")
            sl = payload.get("sl")
            tp = payload.get("tp")
            master_trader = payload.get("master_trader", "Unknown")
            
            # 🔍 DEBUG: Log the exact trade type received
            self.log_message(f"🔍 DEBUG: Raw trade_type received: '{trade_type}' (type: {type(trade_type)})")
            self.log_message(f"🔍 DEBUG: Full payload: {payload}")
            
            self.log_message(f"🎯 Executing copy trade: {trade_type.upper()} {symbol} {volume} lots (from {master_trader})")
            
            # Use provided copy_hash for robust cloning/identification via MT5 comment
            copy_hash = payload.get("copy_hash")
            short_hash = copy_hash[:16] if copy_hash else None  # MT5 comment length limit
            comment = f"CA:{short_hash}" if short_hash else f"Copy:{master_trader}"

            if trade_type.lower() == "buy":
                self.log_message(f"✅ Executing BUY order for {symbol}")
                result = self.execute_buy_order(symbol, volume, sl=sl, tp=tp, comment=comment)
            elif trade_type.lower() == "sell":
                self.log_message(f"✅ Executing SELL order for {symbol}")
                result = self.execute_sell_order(symbol, volume, sl=sl, tp=tp, comment=comment)
            else:
                self.log_message(f"❌ Invalid trade type: '{trade_type}' (should be 'buy' or 'sell')", "ERROR")
                return
            
            # Send execution result back to server
            self.send_execution_result("trade_executed", {
                "success": bool(result),
                "ticket": result if result else None,
                "copy_hash": copy_hash,
                "master_trader": master_trader,
                "master_ticket": payload.get("master_ticket", ""),
                "open_time": datetime.now().isoformat(),
                "original_command": payload
            })
            
        except Exception as e:
            self.log_message(f"❌ Trade command execution error: {e}", "ERROR")
    
    def handle_close_command(self, payload):
        """Close a position from copy trading"""
        try:
            ticket = payload.get("ticket")
            volume = payload.get("volume")
            master_trader = payload.get("master_trader", "Unknown")
            reason = payload.get("reason", "master_closed")
            
            # 🔍 DEBUG: Log the close command details
            self.log_message(f"🔍 DEBUG: Close command received - Ticket: {ticket} (type: {type(ticket)})")
            self.log_message(f"🔍 DEBUG: Full close payload: {payload}")
            
            self.log_message(f"🔒 Closing copy trade: Ticket {ticket} (from {master_trader}, reason: {reason})")
            
            result = False
            actual_ticket_closed = None
            
            # Try closing by ticket if provided and valid
            if ticket is not None:
                # Convert ticket to int if it's a string
                if isinstance(ticket, str):
                    try:
                        ticket = int(ticket)
                        self.log_message(f"🔍 DEBUG: Converted ticket to int: {ticket}")
                    except ValueError:
                        self.log_message(f"❌ Invalid ticket format: {ticket}", "ERROR")
                        ticket = None
                
                if ticket is not None:
                    result = self.close_position(ticket, volume)
                    if result:
                        actual_ticket_closed = ticket
            
            # If ticket is None or closing by ticket failed, try fallback by copy_hash in comment
            if not result:
                copy_hash = payload.get("copy_hash")
                if copy_hash:
                    short_hash = copy_hash[:16]
                    self.log_message(f"🔍 Fallback: searching for position with hash '{short_hash}' in comment...")
                    try:
                        all_positions = mt5.positions_get()
                        if all_positions:
                            self.log_message(f"🔍 DEBUG: Found {len(all_positions)} open positions")
                            for p in all_positions:
                                position_comment = str(p.comment) if p.comment else ""
                                self.log_message(f"🔍 DEBUG: Position {p.ticket} - Symbol: {p.symbol}, Comment: '{position_comment}'")
                                # Check both CA:hash format and just the hash
                                if position_comment and (short_hash in position_comment or f"CA:{short_hash}" in position_comment):
                                    self.log_message(f"🔍 Fallback: found matching position ticket {p.ticket} with comment '{position_comment}'")
                                    result = self.close_position(p.ticket, volume)
                                    if result:
                                        actual_ticket_closed = p.ticket
                                    break
                            if not result:
                                self.log_message(f"🔍 Fallback: no position found with hash '{short_hash}' in comment")
                                # Additional debug: show what hashes we're looking for vs what we have
                                self.log_message(f"🔍 DEBUG: Looking for hash '{short_hash}' or 'CA:{short_hash}' in comments")
                        else:
                            self.log_message(f"🔍 Fallback: no positions currently open")
                    except Exception as e:
                        self.log_message(f"Fallback close by hash error: {e}", "ERROR")
                else:
                    self.log_message(f"❌ No copy_hash provided for fallback close", "ERROR")
            
            if result:
                self.log_message(f"✅ Copy trade closed successfully: Ticket {actual_ticket_closed}")
            else:
                self.log_message(f"❌ Failed to close copy trade: No matching position found", "ERROR")
            
            # Send close result back to server with copy hash
            copy_hash = payload.get("copy_hash", "")
            self.send_execution_result("trade_closed", {
                "success": result,
                "ticket": actual_ticket_closed,
                "copy_hash": copy_hash,
                "master_trader": master_trader,
                "original_command": payload
            })
            
        except Exception as e:
            self.log_message(f"❌ Close command execution error: {e}", "ERROR")
    
    def handle_modify_command(self, payload):
        """Modify a position (SL/TP) from copy trading"""
        try:
            # Implementation for modifying positions
            ticket = payload.get("ticket")
            new_sl = payload.get("sl")
            new_tp = payload.get("tp")
            
            self.log_message(f"🔧 Modifying trade: Ticket {ticket}")
            
            # TODO: Implement MT5 position modification
            # This would use mt5.order_send with TRADE_ACTION_SLTP
            
        except Exception as e:
            self.log_message(f"❌ Modify command execution error: {e}", "ERROR")
    
    def handle_sync_request(self, payload):
        """Handle sync request from server (usually after server restart)"""
        try:
            reason = payload.get("reason", "unknown")
            self.log_message(f"🔄 Received sync request from server (reason: {reason})", "INFO")
            
            # Send immediate full position sync
            if self.mt5_connected:
                self.send_full_position_sync()
                self.log_message("✅ Completed sync request - sent full position data to server", "SUCCESS")
            else:
                self.log_message("⚠️ Cannot complete sync request - MT5 not connected", "WARNING")
                
        except Exception as e:
            self.log_message(f"❌ Sync request handling error: {e}", "ERROR")
    
    def send_execution_result(self, result_type: str, data: dict):
        """Send trade execution results back to server via WebSocket"""
        try:
            if self.websocket and hasattr(self.websocket, 'sock') and self.websocket.sock:
                # Send via WebSocket for copy trading processing
                message = {
                    "type": result_type,
                    "data": data  # Wrap data in "data" field as backend expects
                }
                self.websocket.send(json.dumps(message))
                self.log_message(f"✅ {result_type} sent via WebSocket successfully")
            else:
                # Fallback to HTTP if WebSocket not available
                self.send_data_to_server(result_type, data)
                self.log_message(f"✅ {result_type} sent via HTTP fallback")
        except Exception as e:
            self.log_message(f"❌ Failed to send execution result: {e}", "ERROR")
            # Try HTTP fallback
            try:
                self.send_data_to_server(result_type, data)
                self.log_message(f"✅ {result_type} sent via HTTP fallback after WebSocket error")
            except Exception as e2:
                self.log_message(f"❌ Both WebSocket and HTTP failed: {e2}", "ERROR")
    
    def on_websocket_error(self, ws, error):
        """WebSocket error handler"""
        self.log_message(f"❌ WebSocket error: {error}", "ERROR")
    
    def on_websocket_close(self, ws, close_status_code, close_msg):
        """WebSocket connection closed"""
        self.log_message(f"🔌 WebSocket disconnected: {close_msg}", "WARNING")
        
        # Auto-reconnect WebSocket if not manually disconnected
        if not self.manual_disconnect and self.web_connected:
            self.log_message("🔄 WebSocket disconnected - attempting to reconnect...", "INFO")
            self.root.after(5000, self.reconnect_websocket)  # Reconnect after 5 seconds
            
    def send_data_to_server(self, data_type: str, data: any):
        """Send data to CopyArena server with proper authentication"""
        try:
            if not self.web_connected or not self.api_token:
                return
                
            server_url = self.server_entry.get().rstrip('/')
            
            # Prepare secure data payload with proper API key
            payload = {
                "api_key": self.api_key,     # Use the user's actual API key (not JWT token)
                "user_id": self.user_id,     # Include user ID for verification  
                "username": self.username,    # Include username for logging
                "type": data_type,
                "timestamp": datetime.now().isoformat(),
                "data": data,
                "client_info": {
                    "version": "1.0",
                    "type": "windows_client",
                    "platform": "Windows"
                }
            }
            
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_token}"
            }
            
            response = self.session.post(
                f"{server_url}/api/ea/data",
                json=payload,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                self.log_message(f"✅ {data_type} sent successfully")
            else:
                self.log_message(f"❌ Failed to send {data_type}: {response.status_code} - {response.text}", "ERROR")
                
        except Exception as e:
            self.log_message(f"Failed to send {data_type}: {e}", "ERROR")
    
    def send_full_position_sync(self):
        """Send complete position snapshot to server for synchronization after reconnection"""
        try:
            if not self.mt5_connected or not self.web_connected:
                return
            
            self.log_message("📊 Performing full position sync after reconnection...", "INFO")
            
            # Force position sync by clearing ALL cached hashes to ensure fresh synchronization
            # This is critical for follower reconnection scenarios where trades may have changed
            self.last_positions_hash = ""  # Clear to force positions update
            self.last_account_hash = ""    # Clear to force account update  
            self.last_orders_hash = ""     # Clear to force orders update
            
            # Send fresh data to server
            self.sync_positions_data()
            self.sync_account_data() 
            self.sync_orders_data()
            
            # Additional: Send explicit reconnection notification to server
            try:
                from datetime import datetime
                reconnect_data = {
                    "event": "client_reconnected",
                    "user_id": self.user_id,
                    "timestamp": datetime.now().isoformat(),
                    "reason": "websocket_reconnection"
                }
                response = requests.post(
                    f"{self.server_entry.get()}/api/client/reconnection-sync",
                    headers={"Authorization": f"Bearer {self.api_token}"},
                    json=reconnect_data,
                    timeout=5
                )
                if response.status_code == 200:
                    self.log_message("📡 Reconnection sync notification sent to server", "INFO")
                else:
                    self.log_message(f"⚠️ Reconnection sync notification failed: {response.status_code}", "WARNING")
            except Exception as notify_err:
                self.log_message(f"⚠️ Failed to notify server of reconnection: {notify_err}", "WARNING")
            
            self.log_message("✅ Full position sync and reconnection notification completed", "SUCCESS")
            
        except Exception as e:
            self.log_message(f"❌ Error during full position sync: {e}", "ERROR")
            
    def run(self):
        """Run the application"""
        try:
            # Auto-connect if enabled
            if self.config.auto_connect:
                self.root.after(1000, self.connect_all)  # Connect after 1 second
                
            self.root.mainloop()
        except KeyboardInterrupt:
            self.disconnect_all()
        finally:
            if self.mt5_connected:
                mt5.shutdown()

def main():
    """Main entry point"""
    try:
        app = CopyArenaClient()
        app.run()
    except Exception as e:
        logger.error(f"Application error: {e}")
        messagebox.showerror("Fatal Error", f"Application failed to start: {e}")

if __name__ == "__main__":
    main()
