import customtkinter as ctk
from PIL import Image
import numpy as np

from finger_cursor.ui.styles import (
    BG_PANEL, COLOR_ACCENT, COLOR_ACCENT_HOVER, COLOR_CRIMSON, 
    COLOR_CRIMSON_HOVER, COLOR_TEXT_MUTED, FONT_TITLE, FONT_SUBTITLE, 
    FONT_HEADER, FONT_TELEMETRY, CORNER_RADIUS, BORDER_WIDTH
)

class DashboardWidget(ctk.CTkFrame):
    """
    Main HUD Panel displaying live camera feed, joints connections skeleton,
    linear pinch trackers, and telemetry statistics.
    """
    def __init__(self, config, parent=None):
        super().__init__(parent, fg_color="transparent")
        self.config = config
        self.init_ui()

    def init_ui(self):
        # 1. Main Grid
        self.grid_columnconfigure(0, weight=3) # Video Feed
        self.grid_columnconfigure(1, weight=1) # Telemetry Stats
        self.grid_rowconfigure(0, weight=0)    # Title
        self.grid_rowconfigure(1, weight=1)    # Panels
        self.grid_rowconfigure(2, weight=0)    # Footer button

        # 2. Header Box
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, columnspan=2, padx=15, pady=(15, 10), sticky="nsew")
        
        lbl_subtitle = ctk.CTkLabel(header_frame, text="VIRTUAL CONTROLLER HUD", text_color=COLOR_ACCENT, font=FONT_SUBTITLE)
        lbl_subtitle.pack(anchor="w")
        lbl_title = ctk.CTkLabel(header_frame, text="REAL-TIME TELEMETRY ENGINE", text_color="#ffffff", font=FONT_TITLE)
        lbl_title.pack(anchor="w", pady=(2, 0))

        # 3. LEFT COLUMN: Camera Viewport
        self.video_container = ctk.CTkFrame(self, fg_color=BG_PANEL, corner_radius=CORNER_RADIUS, border_width=BORDER_WIDTH, border_color="#2c303d")
        self.video_container.grid(row=1, column=0, padx=(15, 10), pady=10, sticky="nsew")
        self.video_container.pack_propagate(False)

        # We display the OpenCV frame on a CTkLabel
        self.video_label = ctk.CTkLabel(self.video_container, text="CAMERA PIPELINE STANDBY\n\nClick 'START ENGINE' to initialize webcam", text_color=COLOR_TEXT_MUTED, font=FONT_HEADER)
        self.video_label.pack(expand=True, fill="both")

        # 4. RIGHT COLUMN: Telemetry HUD Panel
        self.stats_container = ctk.CTkFrame(self, fg_color=BG_PANEL, corner_radius=CORNER_RADIUS, border_width=BORDER_WIDTH, border_color="#2c303d")
        self.stats_container.grid(row=1, column=1, padx=(10, 15), pady=10, sticky="nsew")

        # Header of Stats
        lbl_stats_hdr = ctk.CTkLabel(self.stats_container, text="ENGINE METRICS", text_color=COLOR_ACCENT, font=FONT_HEADER)
        lbl_stats_hdr.pack(anchor="w", padx=15, pady=(15, 10))

        # Grid rows for neat key-value display
        stats_grid = ctk.CTkFrame(self.stats_container, fg_color="transparent")
        stats_grid.pack(fill="x", padx=15, pady=5)
        stats_grid.columnconfigure(0, weight=1)
        stats_grid.columnconfigure(1, weight=1)

        # FPS row
        lbl_fps_label = ctk.CTkLabel(stats_grid, text="Engine Core FPS:", text_color=COLOR_TEXT_MUTED, font=FONT_SUBTITLE)
        lbl_fps_label.grid(row=0, column=0, sticky="w", pady=5)
        self.lbl_fps_val = ctk.CTkLabel(stats_grid, text="0.0 Hz", text_color="#ffffff", font=FONT_TELEMETRY)
        self.lbl_fps_val.grid(row=0, column=1, sticky="e", pady=5)

        # Gesture row
        lbl_gest_label = ctk.CTkLabel(stats_grid, text="Active State:", text_color=COLOR_TEXT_MUTED, font=FONT_SUBTITLE)
        lbl_gest_label.grid(row=1, column=0, sticky="w", pady=5)
        self.lbl_gest_val = ctk.CTkLabel(stats_grid, text="STANDBY", text_color="#ffffff", font=FONT_TELEMETRY)
        self.lbl_gest_val.grid(row=1, column=1, sticky="e", pady=5)

        # Screen coordinates row
        lbl_coord_label = ctk.CTkLabel(stats_grid, text="Cursor Position:", text_color=COLOR_TEXT_MUTED, font=FONT_SUBTITLE)
        lbl_coord_label.grid(row=2, column=0, sticky="w", pady=5)
        self.lbl_coord_val = ctk.CTkLabel(stats_grid, text="X: 0, Y: 0", text_color="#ffffff", font=FONT_TELEMETRY)
        self.lbl_coord_val.grid(row=2, column=1, sticky="e", pady=5)

        # Hand detection status row
        lbl_hand_label = ctk.CTkLabel(stats_grid, text="Hand Presence:", text_color=COLOR_TEXT_MUTED, font=FONT_SUBTITLE)
        lbl_hand_label.grid(row=3, column=0, sticky="w", pady=5)
        self.lbl_hand_val = ctk.CTkLabel(stats_grid, text="OFFLINE", text_color=COLOR_CRIMSON, font=FONT_TELEMETRY)
        self.lbl_hand_val.grid(row=3, column=1, sticky="e", pady=5)

        # Separator line
        sep = ctk.CTkFrame(self.stats_container, height=1, fg_color="#2c303d")
        sep.pack(fill="x", padx=15, pady=15)

        # 5. Linear Pinch Indicators
        lbl_pinch_hdr = ctk.CTkLabel(self.stats_container, text="PINCH PROXIMITY HUD", text_color=COLOR_ACCENT, font=FONT_HEADER)
        lbl_pinch_hdr.pack(anchor="w", padx=15, pady=(0, 10))

        # Left Pinch Progress bar
        lbl_lp = ctk.CTkLabel(self.stats_container, text="Index / Thumb Pinch Ratio:", text_color=COLOR_TEXT_MUTED, font=FONT_SUBTITLE)
        lbl_lp.pack(anchor="w", padx=15, pady=(5, 2))
        
        self.progress_left = ctk.CTkProgressBar(self.stats_container, progress_color=COLOR_ACCENT, fg_color="#10141d", height=8, corner_radius=4)
        self.progress_left.pack(fill="x", padx=15, pady=(0, 5))
        self.progress_left.set(0.0)

        # Right Pinch Progress bar
        lbl_rp = ctk.CTkLabel(self.stats_container, text="Index / Middle Pinch Ratio:", text_color=COLOR_TEXT_MUTED, font=FONT_SUBTITLE)
        lbl_rp.pack(anchor="w", padx=15, pady=(10, 2))
        
        self.progress_right = ctk.CTkProgressBar(self.stats_container, progress_color=COLOR_ACCENT, fg_color="#10141d", height=8, corner_radius=4)
        self.progress_right.pack(fill="x", padx=15, pady=(0, 5))
        self.progress_right.set(0.0)

        # 6. footer button panel (START ENGINE)
        btn_container = ctk.CTkFrame(self, fg_color="transparent")
        btn_container.grid(row=2, column=0, columnspan=2, padx=15, pady=(10, 15), sticky="nsew")

        self.toggle_btn = ctk.CTkButton(
            btn_container, 
            text="START ENGINE", 
            font=(FONT_SUBTITLE[0], 14, "bold"),
            fg_color=COLOR_ACCENT, 
            text_color="#000000",
            hover_color=COLOR_ACCENT_HOVER,
            height=45,
            corner_radius=CORNER_RADIUS
        )
        self.toggle_btn.pack(fill="both")

    def update_frame(self, cv_frame, data):
        """Displays OpenCV feed frame on Tkinter label thread-safely."""
        if cv_frame is None:
            return
        
        # Dimensions
        container_w = self.video_container.winfo_width()
        container_h = self.video_container.winfo_height()
        
        # Fallbacks for initial load
        if container_w <= 10 or container_h <= 10:
            container_w, container_h = 560, 420
            
        # Resize to fit container perfectly while keeping standard camera ratio
        # OpenCV frame is H x W x C
        frame_h, frame_w = cv_frame.shape[:2]
        ratio = min(container_w / frame_w, container_h / frame_h)
        target_w = int(frame_w * ratio)
        target_h = int(frame_h * ratio)

        # Convert back from numpy BGR matrix to PIL image
        pil_image = Image.fromarray(cv_frame)
        ctk_image = ctk.CTkImage(light_image=pil_image, dark_image=pil_image, size=(target_w, target_h))
        
        self.video_label.configure(image=ctk_image, text="")
        # Store a hard reference to prevent garbage collection
        self.video_label.image = ctk_image

        # Update HUD numbers if telemetry data is available
        if data:
            self.lbl_fps_val.configure(text=f"{data['fps']:.1f} Hz")
            self.lbl_gest_val.configure(text=f"{data['gesture'].upper()}")
            
            cx, cy = data['cursor_coords']
            self.lbl_coord_val.configure(text=f"X: {int(cx)}, Y: {int(cy)}")
            
            if data['hand_present']:
                self.lbl_hand_val.configure(text="TRACKING", text_color=COLOR_ACCENT)
            else:
                self.lbl_hand_val.configure(text="SCANNING", text_color=COLOR_CRIMSON)

            # Left pinch progress mapping: Squeezing moves progress bar from 0.0 towards 1.0
            # Squeezed hand means distance goes towards 0.0, open hand is ~0.3
            left_p = min(1.0, max(0.0, (0.32 - data['pinch_dist_left']) / (0.32 - 0.07))) if data['hand_present'] else 0.0
            right_p = min(1.0, max(0.0, (0.32 - data['pinch_dist_right']) / (0.32 - 0.07))) if data['hand_present'] else 0.0
            
            self.progress_left.set(left_p)
            self.progress_right.set(right_p)

    def reset_view(self):
        """Clears webcam elements back to standby modes."""
        self.video_label.configure(image=None, text="CAMERA PIPELINE STANDBY\n\nClick 'START ENGINE' to initialize webcam")
        self.lbl_fps_val.configure(text="0.0 Hz")
        self.lbl_gest_val.configure(text="STANDBY")
        self.lbl_coord_val.configure(text="X: 0, Y: 0")
        self.lbl_hand_val.configure(text="OFFLINE", text_color=COLOR_CRIMSON)
        self.progress_left.set(0.0)
        self.progress_right.set(0.0)
