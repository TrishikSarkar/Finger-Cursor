import customtkinter as ctk
import sys
import logging

from finger_cursor.config import ConfigManager
from finger_cursor.camera import CameraWorker
from finger_cursor.ui.styles import (
    BG_MAIN, BG_PANEL, COLOR_ACCENT, COLOR_ACCENT_HOVER, COLOR_CRIMSON, 
    COLOR_CRIMSON_HOVER, COLOR_TEXT_MUTED, FONT_TITLE, FONT_SUBTITLE, 
    FONT_HEADER, CORNER_RADIUS, BORDER_WIDTH
)
from finger_cursor.ui.dashboard import DashboardWidget
from finger_cursor.ui.settings import SettingsWidget
from finger_cursor.ui.calibration import CalibrationWidget

logger = logging.getLogger("VirtualMouse.MainWindow")

class MainWindow(ctk.CTk):
    """
    Master desktop application window.
    Features:
    - Elegant side-dock dashboard navigation deck
    - Live high-frequency camera-polling loop (60 FPS)
    - Concurrency thread governor
    - Safe system clean shutdown exit hooks
    """
    def __init__(self):
        super().__init__()
        
        # Configure theme and dimensions
        self.title("CyberCursor: macOS Premium Virtual Mouse")
        self.geometry("1020x680")
        self.resizable(False, False)
        self.configure(fg_color=BG_MAIN)
        
        # Dynamic Managers
        self.config_manager = ConfigManager()
        self.camera_worker = None

        # Build UI layout structure
        self.init_ui()

        # Force the window to the frontmost layer on macOS over VS Code
        self.lift()
        self.attributes("-topmost", True)
        self.after(500, lambda: self.attributes("-topmost", False))
        self.focus_force()

        # Safely shut down background processes when clicking Close
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    def init_ui(self):
        # 1. Split window into Sidebar (left) and Page Container (right)
        self.grid_columnconfigure(0, weight=0, minsize=200) # Sidebar
        self.grid_columnconfigure(1, weight=1)              # Pages Container
        self.grid_rowconfigure(0, weight=1)

        # 2. LEFT SIDEBAR PANEL
        self.sidebar_frame = ctk.CTkFrame(self, fg_color=BG_PANEL, corner_radius=0, border_width=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")

        # Sidebar Title header
        lbl_logo = ctk.CTkLabel(
            self.sidebar_frame, 
            text="CYBERCURSOR", 
            text_color=COLOR_ACCENT, 
            font=(FONT_TITLE[0], 18, "bold")
        )
        lbl_logo.pack(anchor="w", padx=20, pady=(25, 5))
        
        lbl_ver = ctk.CTkLabel(
            self.sidebar_frame, 
            text="macOS Premium v1.0", 
            text_color=COLOR_TEXT_MUTED, 
            font=(FONT_CAPTION := (FONT_SUBTITLE[0], 10, "normal"))
        )
        lbl_ver.pack(anchor="w", padx=20, pady=(0, 20))

        # Nav Buttons list
        self.nav_buttons = []
        nav_items = [
            ("🏠   Dashboard", 0),
            ("⚙️   System Preferences", 1),
            ("📐   Calibration Lab", 2),
            ("❓   Help & Manual", 3)
        ]
        
        for text, index in nav_items:
            btn = ctk.CTkButton(
                self.sidebar_frame,
                text=text,
                font=(FONT_SUBTITLE[0], 12, "bold"),
                anchor="w",
                fg_color="transparent",
                text_color="#ffffff",
                hover_color="#1a202c",
                height=40,
                corner_radius=8,
                command=lambda idx=index: self.switch_page(idx)
            )
            btn.pack(fill="x", padx=12, pady=5)
            self.nav_buttons.append(btn)

        # Status Bar row
        self.lbl_status = ctk.CTkLabel(
            self.sidebar_frame, 
            text="● ENGINE OFFLINE", 
            text_color=COLOR_CRIMSON, 
            font=FONT_CAPTION
        )
        self.lbl_status.pack(side="bottom", anchor="w", padx=20, pady=20)

        # 3. RIGHT CONTENT CONTAINER
        self.pages_container = ctk.CTkFrame(self, fg_color="transparent")
        self.pages_container.grid(row=0, column=1, sticky="nsew")
        self.pages_container.grid_columnconfigure(0, weight=1)
        self.pages_container.grid_rowconfigure(0, weight=1)

        # Instantiate stack frames
        self.dashboard_page = DashboardWidget(self.config_manager, self.pages_container)
        self.settings_page = SettingsWidget(self.config_manager, self.pages_container)
        self.calibration_page = CalibrationWidget(self.config_manager, self.pages_container)
        self.help_page = self.create_help_page()

        # Grid them all into the same coordinate spot (stacked overlay)
        self.pages = [self.dashboard_page, self.settings_page, self.calibration_page, self.help_page]
        for page in self.pages:
            page.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        # Set default active page
        self.switch_page(0)

        # Bind Dashboard start stop trigger
        self.dashboard_page.toggle_btn.configure(command=self.toggle_tracking_engine)

        # Start recursive high-frequency thread polling loop
        self.poll_camera()

    def switch_page(self, page_index):
        """Flips panels by raising active ones to front."""
        # 1. Raise active frame overlay
        self.pages[page_index].tkraise()

        # 2. Highlights active sidebar button
        for idx, btn in enumerate(self.nav_buttons):
            if idx == page_index:
                btn.configure(fg_color=COLOR_ACCENT, text_color="#000000", hover_color=COLOR_ACCENT_HOVER)
            else:
                btn.configure(fg_color="transparent", text_color="#ffffff", hover_color="#1a202c")

    def toggle_tracking_engine(self):
        """Safely boots or kills the background camera tracking pipelines."""
        if self.camera_worker is None or not self.camera_worker.running:
            # START THE ENGINE
            self.camera_worker = CameraWorker(self.config_manager)
            self.camera_worker.start()
            
            # Update Dashboard Button state to STOP Red
            self.dashboard_page.toggle_btn.configure(
                text="STOP ENGINE", 
                fg_color=COLOR_CRIMSON,
                hover_color=COLOR_CRIMSON_HOVER,
                text_color="#ffffff"
            )
            self.lbl_status.configure(text="● TRACKING ACTIVE", text_color=COLOR_ACCENT)
            logger.info("Background webcam tracking engine enabled.")
        else:
            # STOP THE ENGINE
            self.camera_worker.stop()
            self.camera_worker = None
            
            # Reset visual dashboard widgets back to standbys
            self.dashboard_page.reset_view()
            
            # Update Dashboard Button state back to START Green/Cyan
            self.dashboard_page.toggle_btn.configure(
                text="START ENGINE", 
                fg_color=COLOR_ACCENT,
                hover_color=COLOR_ACCENT_HOVER,
                text_color="#000000"
            )
            self.lbl_status.configure(text="● ENGINE OFFLINE", text_color=COLOR_CRIMSON)
            logger.info("Background webcam tracking engine terminated.")

    def poll_camera(self):
        """Standard main thread polling routine updating GUI thread-safely."""
        if self.camera_worker and self.camera_worker.running:
            # Thread-safe read variables using lock
            with self.camera_worker.lock:
                frame = self.camera_worker.latest_frame
                data = self.camera_worker.latest_data
            
            if frame is not None:
                # Dispatches updates to pages synchronously
                self.dashboard_page.update_frame(frame, data)
                self.calibration_page.update_live_metrics(data)
                
        # Schedules next poll in 16ms (matches ~60 frames-per-second smoothly!)
        self.after(16, self.poll_camera)

    def create_help_page(self):
        """Constructs Help layout inside the stacked cards list."""
        page = ctk.CTkFrame(self.pages_container, fg_color="transparent")
        
        # Center card container
        card = ctk.CTkFrame(page, fg_color=BG_PANEL, corner_radius=CORNER_RADIUS, border_width=BORDER_WIDTH, border_color="#2c303d")
        card.pack(fill="both", expand=True, padx=15, pady=15)

        lbl_hdr = ctk.CTkLabel(card, text="HELP & DIRECTIONS GUIDE", text_color=COLOR_ACCENT, font=FONT_HEADER)
        lbl_hdr.pack(anchor="w", padx=25, pady=(25, 10))

        help_text = (
            "### 🚀 HOW TO OPERATE VIRTUAL CURSOR\n\n"
            "1. Access Rights: Ensure your terminal has macOS Accessibility privileges. See ACCESSIBILITY_GUIDE.md for details.\n\n"
            "2. Engine Boot: Navigate to the Dashboard, and click 'START ENGINE' to begin camera analysis. The AI takes a couple of seconds to pre-load structures.\n\n"
            "3. Positioning: Align your hand comfortably in front of the lens. The Index tip will act as the cursor target.\n\n"
            "4. Click Trigger: Squeeze your Index and Thumb tips together in a brief pinch to trigger a Left Click. Squeeze Index and Middle tips to Right Click.\n\n"
            "5. Hold-to-Drag: Pinch your Index and Thumb tips together and hold for 350ms. Moving your hand while pinched will drag icons natively on the desktop.\n\n"
            "6. Scroll Page: Squeeze your Thumb and Ring finger together. Wave your hand vertically up/down to scroll windows or browsers smoothly.\n\n"
            "7. Calibration lab: If hand sizes differ or comfortable physical boundaries need tweaks, head over to the Calibration tab to calibrate custom zones."
        )

        lbl_body = ctk.CTkLabel(
            card, 
            text=help_text, 
            text_color="#ffffff", 
            font=FONT_SUBTITLE, 
            wraplength=680,
            justify="left"
        )
        lbl_body.pack(anchor="w", padx=25, pady=10)

        return page

    def on_closing(self):
        """Safe thread destruction hooks upon window close."""
        logger.info("Shutdown requested. Terminating pipelines...")
        if self.camera_worker and self.camera_worker.running:
            self.camera_worker.stop()
        self.destroy()
        sys.exit(0)
