import customtkinter as ctk
import tkinter.messagebox as mbox

from finger_cursor.ui.styles import (
    BG_PANEL, BG_PANEL_ALT, COLOR_ACCENT, COLOR_ACCENT_HOVER, COLOR_CRIMSON, 
    COLOR_CRIMSON_HOVER, COLOR_TEXT_MUTED, FONT_TITLE, FONT_SUBTITLE, 
    FONT_HEADER, FONT_TELEMETRY, FONT_CAPTION, CORNER_RADIUS, BORDER_WIDTH
)

class CalibrationWidget(ctk.CTkFrame):
    """
    Interactive calibration wizard.
    Allows users to:
    1. Calibrate the physical tracking bounds (Top-Left and Bottom-Right corners)
    2. Calibrate left pinch and right pinch thresholds to match their hand size
    """
    def __init__(self, config, parent=None):
        super().__init__(parent, fg_color="transparent")
        self.config = config
        self.live_left_dist = 0.0
        self.live_right_dist = 0.0
        self.live_index_x = 0.0
        self.live_index_y = 0.0
        
        self.init_ui()

    def init_ui(self):
        # Grid settings
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=2) # Wizards
        self.grid_columnconfigure(1, weight=1) # Telemetry

        # 1. Header Box
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, columnspan=2, padx=15, pady=(15, 10), sticky="nsew")
        
        lbl_subtitle = ctk.CTkLabel(header_frame, text="CALIBRATION LAB", text_color=COLOR_ACCENT, font=FONT_SUBTITLE)
        lbl_subtitle.pack(anchor="w")
        lbl_title = ctk.CTkLabel(header_frame, text="BOUNDS & SENSORS ADJUSTMENT", text_color="#ffffff", font=FONT_TITLE)
        lbl_title.pack(anchor="w", pady=(2, 0))

        # 2. LEFT COLUMN: Calibration cards
        wizards_container = ctk.CTkFrame(self, fg_color=BG_PANEL, corner_radius=CORNER_RADIUS, border_width=BORDER_WIDTH, border_color="#2c303d")
        wizards_container.grid(row=1, column=0, padx=(15, 10), pady=10, sticky="nsew")

        # Bounding box wizard card
        bounds_card = ctk.CTkFrame(wizards_container, fg_color=BG_PANEL_ALT, corner_radius=10, border_width=1, border_color="#2c303d")
        bounds_card.pack(fill="x", padx=15, pady=15)
        
        lbl_bc_title = ctk.CTkLabel(bounds_card, text="📐 PHYSICAL BOUNDARY CALIBRATION", text_color=COLOR_ACCENT, font=FONT_HEADER)
        lbl_bc_title.pack(anchor="w", padx=15, pady=(12, 5))
        
        lbl_bc_desc = ctk.CTkLabel(
            bounds_card, 
            text="Calibrate the movement area of your index finger. Place your index tip in the top-left corner of your comfortable reach, hold it still, and click Top-Left. Repeat for Bottom-Right.", 
            text_color=COLOR_TEXT_MUTED, 
            font=FONT_SUBTITLE, 
            wraplength=380,
            justify="left"
        )
        lbl_bc_desc.pack(anchor="w", padx=15, pady=(0, 10))

        bounds_btn_frame = ctk.CTkFrame(bounds_card, fg_color="transparent")
        bounds_btn_frame.pack(fill="x", padx=15, pady=(0, 12))
        
        self.btn_top_left = ctk.CTkButton(
            bounds_btn_frame, 
            text="SET TOP-LEFT", 
            fg_color="#10141d", 
            text_color=COLOR_ACCENT,
            hover_color="#1f242e",
            border_width=1,
            border_color=COLOR_ACCENT,
            corner_radius=8,
            command=self.save_top_left,
            height=35
        )
        self.btn_top_left.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.btn_bot_right = ctk.CTkButton(
            bounds_btn_frame, 
            text="SET BOTTOM-RIGHT", 
            fg_color="#10141d", 
            text_color=COLOR_ACCENT,
            hover_color="#1f242e",
            border_width=1,
            border_color=COLOR_ACCENT,
            corner_radius=8,
            command=self.save_bot_right,
            height=35
        )
        self.btn_bot_right.pack(side="right", fill="x", expand=True, padx=(10, 0))

        # Pinch click calibration card
        pinch_card = ctk.CTkFrame(wizards_container, fg_color=BG_PANEL_ALT, corner_radius=10, border_width=1, border_color="#2c303d")
        pinch_card.pack(fill="x", padx=15, pady=(0, 15))

        lbl_pc_title = ctk.CTkLabel(pinch_card, text="🤌 GESTURE COMPRESSION PROFILES", text_color=COLOR_ACCENT, font=FONT_HEADER)
        lbl_pc_title.pack(anchor="w", padx=15, pady=(12, 5))
        
        lbl_pc_desc = ctk.CTkLabel(
            pinch_card, 
            text="Perform the pinch gesture firmly and hold it in front of the camera, then click the corresponding button to lock in your custom squeeze profile.", 
            text_color=COLOR_TEXT_MUTED, 
            font=FONT_SUBTITLE, 
            wraplength=380,
            justify="left"
        )
        lbl_pc_desc.pack(anchor="w", padx=15, pady=(0, 10))

        pinch_btn_frame = ctk.CTkFrame(pinch_card, fg_color="transparent")
        pinch_btn_frame.pack(fill="x", padx=15, pady=(0, 12))

        self.btn_cal_left = ctk.CTkButton(
            pinch_btn_frame, 
            text="CALIBRATE LEFT PINCH", 
            fg_color="#10141d", 
            text_color=COLOR_ACCENT,
            hover_color="#1f242e",
            border_width=1,
            border_color=COLOR_ACCENT,
            corner_radius=8,
            command=self.save_left_pinch,
            height=35
        )
        self.btn_cal_left.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.btn_cal_right = ctk.CTkButton(
            pinch_btn_frame, 
            text="CALIBRATE RIGHT PINCH", 
            fg_color="#10141d", 
            text_color=COLOR_ACCENT,
            hover_color="#1f242e",
            border_width=1,
            border_color=COLOR_ACCENT,
            corner_radius=8,
            command=self.save_right_pinch,
            height=35
        )
        self.btn_cal_right.pack(side="right", fill="x", expand=True, padx=(10, 0))

        # Reset button
        self.btn_reset = ctk.CTkButton(
            wizards_container, 
            text="RESTORE INITIAL FACTORY CALIBRATIONS", 
            font=(FONT_SUBTITLE[0], 11, "bold"),
            fg_color=COLOR_CRIMSON, 
            text_color="#ffffff",
            hover_color=COLOR_CRIMSON_HOVER,
            corner_radius=CORNER_RADIUS,
            command=self.reset_calibrations,
            height=35
        )
        self.btn_reset.pack(fill="x", padx=15, pady=(0, 15))

        # 3. RIGHT COLUMN: Live Telemetry Values
        telemetry_container = ctk.CTkFrame(self, fg_color=BG_PANEL, corner_radius=CORNER_RADIUS, border_width=BORDER_WIDTH, border_color="#2c303d")
        telemetry_container.grid(row=1, column=1, padx=(10, 15), pady=10, sticky="nsew")

        lbl_tel_title = ctk.CTkLabel(telemetry_container, text="LIVE SENSOR FEED", text_color=COLOR_ACCENT, font=FONT_HEADER)
        lbl_tel_title.pack(anchor="w", padx=15, pady=(15, 10))

        tel_grid = ctk.CTkFrame(telemetry_container, fg_color="transparent")
        tel_grid.pack(fill="x", padx=15, pady=5)
        tel_grid.columnconfigure(0, weight=1)
        tel_grid.columnconfigure(1, weight=1)

        # Index coordinates
        lbl_tel_idx = ctk.CTkLabel(tel_grid, text="LIVE INDEX X / Y:", text_color=COLOR_TEXT_MUTED, font=FONT_SUBTITLE)
        lbl_tel_idx.grid(row=0, column=0, sticky="w", pady=8)
        self.idx_val = ctk.CTkLabel(tel_grid, text="0.00, 0.00", text_color="#ffffff", font=FONT_TELEMETRY)
        self.idx_val.grid(row=0, column=1, sticky="e", pady=8)

        # Left pinch ratio
        lbl_tel_lp = ctk.CTkLabel(tel_grid, text="LEFT PINCH RATIO:", text_color=COLOR_TEXT_MUTED, font=FONT_SUBTITLE)
        lbl_tel_lp.grid(row=1, column=0, sticky="w", pady=8)
        self.lp_val = ctk.CTkLabel(tel_grid, text="0.000", text_color="#ffffff", font=FONT_TELEMETRY)
        self.lp_val.grid(row=1, column=1, sticky="e", pady=8)

        # Right pinch ratio
        lbl_tel_rp = ctk.CTkLabel(tel_grid, text="RIGHT PINCH RATIO:", text_color=COLOR_TEXT_MUTED, font=FONT_SUBTITLE)
        lbl_tel_rp.grid(row=2, column=0, sticky="w", pady=8)
        self.rp_val = ctk.CTkLabel(tel_grid, text="0.000", text_color="#ffffff", font=FONT_TELEMETRY)
        self.rp_val.grid(row=2, column=1, sticky="e", pady=8)

        # Saved active bounds
        lbl_tel_bounds = ctk.CTkLabel(tel_grid, text="SAVED BOUNDS:", text_color=COLOR_TEXT_MUTED, font=FONT_SUBTITLE)
        lbl_tel_bounds.grid(row=3, column=0, sticky="nw", pady=8)
        box_x = self.config.get("active_box_x", [0.25, 0.75])
        box_y = self.config.get("active_box_y", [0.25, 0.70])
        self.active_val = ctk.CTkLabel(tel_grid, text=f"X: {box_x[0]:.2f}-{box_x[1]:.2f}\nY: {box_y[0]:.2f}-{box_y[1]:.2f}", text_color="#ffffff", font=FONT_TELEMETRY, justify="right")
        self.active_val.grid(row=3, column=1, sticky="ne", pady=8)

        # Saved thresholds
        lbl_tel_thresh = ctk.CTkLabel(tel_grid, text="SAVED THRESHOLDS:", text_color=COLOR_TEXT_MUTED, font=FONT_SUBTITLE)
        lbl_tel_thresh.grid(row=4, column=0, sticky="nw", pady=8)
        self.thresh_val = ctk.CTkLabel(tel_grid, text=f"Left: {self.config.get('left_threshold'):.2f}\nRight: {self.config.get('right_threshold'):.2f}", text_color="#ffffff", font=FONT_TELEMETRY, justify="right")
        self.thresh_val.grid(row=4, column=1, sticky="ne", pady=8)

        # Separator line
        ctk.CTkFrame(telemetry_container, height=1, fg_color="#2c303d").pack(fill="x", padx=15, pady=15)

        # Info card
        info_panel = ctk.CTkFrame(telemetry_container, fg_color="#0c191a", corner_radius=8, border_width=1, border_color="#133d3b")
        info_panel.pack(fill="both", padx=15, pady=(0, 15), expand=True)

        info_txt = ctk.CTkLabel(
            info_panel, 
            text="ℹ️ Why Calibrate?\n"
                 "1. Bounds set comfortable arm sweep ranges, letting you select screen corners without stretching.\n"
                 "2. Compression thresholds prevent accidental click triggers while moving fingers.", 
            text_color=COLOR_ACCENT, 
            font=FONT_CAPTION, 
            wraplength=190,
            justify="left"
        )
        info_txt.pack(padx=12, pady=12, fill="both")

    def update_live_metrics(self, tracking_data):
        """Dynamic feed from camera thread allowing telemetry data visualization."""
        if tracking_data and tracking_data['hand_present']:
            cx, cy = tracking_data['index_coords']
            self.live_index_x = cx
            self.live_index_y = cy
            self.idx_val.configure(text=f"{cx:.2f}, {cy:.2f}")

            self.live_left_dist = tracking_data['pinch_dist_left']
            self.live_right_dist = tracking_data['pinch_dist_right']
            
            self.lp_val.configure(text=f"{self.live_left_dist:.3f}")
            self.rp_val.configure(text=f"{self.live_right_dist:.3f}")
        else:
            self.idx_val.configure(text="NO HAND DETECTED")
            self.lp_val.configure(text="0.000")
            self.rp_val.configure(text="0.000")

    def save_top_left(self):
        """Sets the Top-Left tracking boundaries in the configuration."""
        if self.live_index_x == 0.0 and self.live_index_y == 0.0:
            mbox.showwarning("Calibration Error", "Cannot calibrate! Ensure your hand is visible and tracked by the camera.")
            return

        box_x = list(self.config.get("active_box_x", [0.25, 0.75]))
        box_y = list(self.config.get("active_box_y", [0.25, 0.70]))
        
        # Top-Left represents the minimum bounds
        box_x[0] = self.live_index_x
        box_y[0] = self.live_index_y

        self.config.set("active_box_x", box_x)
        self.config.set("active_box_y", box_y)
        self.refresh_saved_labels()
        mbox.showinfo("Calibration Successful", f"Top-Left Bound updated to:\nX: {box_x[0]:.2f}, Y: {box_y[0]:.2f}")

    def save_bot_right(self):
        """Sets the Bottom-Right tracking boundaries in the configuration."""
        if self.live_index_x == 0.0 and self.live_index_y == 0.0:
            mbox.showwarning("Calibration Error", "Cannot calibrate! Ensure your hand is visible and tracked by the camera.")
            return

        box_x = list(self.config.get("active_box_x", [0.25, 0.75]))
        box_y = list(self.config.get("active_box_y", [0.25, 0.70]))
        
        # Bottom-Right represents the maximum bounds
        box_x[1] = self.live_index_x
        box_y[1] = self.live_index_y

        self.config.set("active_box_x", box_x)
        self.config.set("active_box_y", box_y)
        self.refresh_saved_labels()
        mbox.showinfo("Calibration Successful", f"Bottom-Right Bound updated to:\nX: {box_x[1]:.2f}, Y: {box_y[1]:.2f}")

    def save_left_pinch(self):
        """Measures current left pinch ratio and saves it as left_threshold with a 15% tolerance."""
        if self.live_left_dist <= 0.0:
            mbox.showwarning("Calibration Error", "Cannot calibrate! Ensure your hand is visible and performing left pinch.")
            return

        # We add 15% tolerance to make it easy to trigger without physical stress
        new_thresh = float(self.live_left_dist * 1.15)
        self.config.set("left_threshold", new_thresh)
        self.refresh_saved_labels()
        mbox.showinfo("Calibration Successful", f"Left Pinch Trigger Threshold set to: {new_thresh:.3f}")

    def save_right_pinch(self):
        """Measures current right pinch ratio and saves it as right_threshold with a 15% tolerance."""
        if self.live_right_dist <= 0.0:
            mbox.showwarning("Calibration Error", "Cannot calibrate! Ensure your hand is visible and performing right pinch.")
            return

        new_thresh = float(self.live_right_dist * 1.15)
        self.config.set("right_threshold", new_thresh)
        self.refresh_saved_labels()
        mbox.showinfo("Calibration Successful", f"Right Pinch Trigger Threshold set to: {new_thresh:.3f}")

    def reset_calibrations(self):
        """Restores factory presets."""
        self.config.reset_to_defaults()
        self.refresh_saved_labels()
        mbox.showinfo("Factory Reset", "All calibrations and boundary limits have been reset to default values.")

    def refresh_saved_labels(self):
        """Refreshes text display widgets with newly saved values."""
        box_x = self.config.get("active_box_x", [0.25, 0.75])
        box_y = self.config.get("active_box_y", [0.25, 0.70])
        self.active_val.configure(text=f"X: {box_x[0]:.2f}-{box_x[1]:.2f}\nY: {box_y[0]:.2f}-{box_y[1]:.2f}")

        left_t = self.config.get("left_threshold")
        right_t = self.config.get("right_threshold")
        self.thresh_val.configure(text=f"Left: {left_t:.2f}\nRight: {right_t:.2f}")
