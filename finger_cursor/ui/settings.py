import customtkinter as ctk

from finger_cursor.ui.styles import (
    BG_PANEL, BG_PANEL_ALT, COLOR_ACCENT, COLOR_ACCENT_HOVER, COLOR_CRIMSON, 
    COLOR_CRIMSON_HOVER, COLOR_TEXT_MUTED, FONT_TITLE, FONT_SUBTITLE, 
    FONT_HEADER, FONT_TELEMETRY, CORNER_RADIUS, BORDER_WIDTH
)

class SettingsWidget(ctk.CTkFrame):
    """
    Settings Dashboard containing customizable sliders and selectors.
    Modifies configuration settings dynamically.
    """
    def __init__(self, config, parent=None):
        super().__init__(parent, fg_color="transparent")
        self.config = config
        self.init_ui()

    def init_ui(self):
        # Create a vertical scrollable area
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Title block
        title_frame = ctk.CTkFrame(self, fg_color="transparent")
        title_frame.grid(row=0, column=0, padx=15, pady=(15, 10), sticky="nsew")
        
        lbl_subtitle = ctk.CTkLabel(title_frame, text="TRACKING PARAMETERS", text_color=COLOR_ACCENT, font=FONT_SUBTITLE)
        lbl_subtitle.pack(anchor="w")
        lbl_title = ctk.CTkLabel(title_frame, text="SYSTEM PREFERENCES", text_color="#ffffff", font=FONT_TITLE)
        lbl_title.pack(anchor="w", pady=(2, 0))

        # Scrollable panel containing all settings widgets
        scroll_frame = ctk.CTkScrollableFrame(
            self, 
            fg_color=BG_PANEL, 
            corner_radius=CORNER_RADIUS, 
            border_width=BORDER_WIDTH, 
            border_color="#2c303d"
        )
        scroll_frame.grid(row=1, column=0, padx=15, pady=(5, 15), sticky="nsew")

        # ---------------- GROUP 1: PHYSICS & SPEEDS ----------------
        phys_group = self.create_group_box(scroll_frame, "CURSOR PHYSICS")
        
        self.sens_slider, self.sens_val = self.create_slider_row(
            phys_group, "Sensitivity Multiplier", 0.5, 4.0, self.config.get("sensitivity"), 0.1, "%s x"
        )
        self.sens_slider.configure(command=lambda v: self.save_slider_val("sensitivity", v, self.sens_val, "%s x"))

        self.accel_slider, self.accel_val = self.create_slider_row(
            phys_group, "Acceleration Factor", 1.0, 3.0, self.config.get("acceleration"), 0.1, "%s x"
        )
        self.accel_slider.configure(command=lambda v: self.save_slider_val("acceleration", v, self.accel_val, "%s x"))

        self.dead_slider, self.dead_val = self.create_slider_row(
            phys_group, "Drift Dead-Band", 0.0, 5.0, self.config.get("deadzone"), 0.1, "%s px"
        )
        self.dead_slider.configure(command=lambda v: self.save_slider_val("deadzone", v, self.dead_val, "%s px"))

        # ---------------- GROUP 2: GESTURES & PINCHES ----------------
        pinch_group = self.create_group_box(scroll_frame, "GESTURE THRESHOLDS")

        self.left_slider, self.left_val = self.create_slider_row(
            pinch_group, "Left Click Threshold", 0.05, 0.35, self.config.get("left_threshold"), 0.01, "%s"
        )
        self.left_slider.configure(command=lambda v: self.save_slider_val("left_threshold", v, self.left_val, "%s"))

        self.right_slider, self.right_val = self.create_slider_row(
            pinch_group, "Right Click Threshold", 0.05, 0.35, self.config.get("right_threshold"), 0.01, "%s"
        )
        self.right_slider.configure(command=lambda v: self.save_slider_val("right_threshold", v, self.right_val, "%s"))

        self.scroll_slider, self.scroll_val = self.create_slider_row(
            pinch_group, "Scroll Mode Threshold", 0.05, 0.35, self.config.get("scroll_threshold"), 0.01, "%s"
        )
        self.scroll_slider.configure(command=lambda v: self.save_slider_val("scroll_threshold", v, self.scroll_val, "%s"))

        # ---------------- GROUP 3: COGNITIVE OPTIMIZATIONS ----------------
        opt_group = self.create_group_box(scroll_frame, "SMOOTHING FILTERS & SELECTIONS")

        # Dropdowns row
        dropdowns_frame = ctk.CTkFrame(opt_group, fg_color="transparent")
        dropdowns_frame.pack(fill="x", padx=15, pady=5)
        dropdowns_frame.columnconfigure(0, weight=1)
        dropdowns_frame.columnconfigure(1, weight=1)

        # Filter combo
        lbl_filter = ctk.CTkLabel(dropdowns_frame, text="Active Smoothing Mode:", text_color=COLOR_TEXT_MUTED, font=FONT_SUBTITLE)
        lbl_filter.grid(row=0, column=0, sticky="w", pady=5)
        self.filter_combo = ctk.CTkOptionMenu(
            dropdowns_frame, 
            values=["OneEuro Filter", "Kalman Filter"],
            command=self.save_filter_mode,
            button_color=COLOR_ACCENT,
            button_hover_color=COLOR_ACCENT_HOVER,
            fg_color="#10141d",
            dropdown_fg_color=BG_PANEL,
            text_color="#ffffff",
            width=130
        )
        self.filter_combo.grid(row=0, column=1, sticky="e", pady=5)
        self.filter_combo.set("OneEuro Filter" if self.config.get("filter_mode") == "OneEuro" else "Kalman Filter")

        # Hand selection combo
        lbl_hand = ctk.CTkLabel(dropdowns_frame, text="Dominant Hand Target:", text_color=COLOR_TEXT_MUTED, font=FONT_SUBTITLE)
        lbl_hand.grid(row=1, column=0, sticky="w", pady=5)
        self.hand_combo = ctk.CTkOptionMenu(
            dropdowns_frame, 
            values=["Right Hand", "Left Hand"],
            command=self.save_dominant_hand,
            button_color=COLOR_ACCENT,
            button_hover_color=COLOR_ACCENT_HOVER,
            fg_color="#10141d",
            dropdown_fg_color=BG_PANEL,
            text_color="#ffffff",
            width=130
        )
        self.hand_combo.grid(row=1, column=1, sticky="e", pady=5)
        self.hand_combo.set("Right Hand" if self.config.get("dominant_hand") == "Right" else "Left Hand")

        # OneEuro specific filters
        self.cutoff_slider, self.cutoff_val = self.create_slider_row(
            opt_group, "OneEuro Minimum Cutoff", 0.1, 5.0, self.config.get("one_euro_min_cutoff"), 0.1, "%s Hz"
        )
        self.cutoff_slider.configure(command=lambda v: self.save_slider_val("one_euro_min_cutoff", v, self.cutoff_val, "%s Hz"))

        self.beta_slider, self.beta_val = self.create_slider_row(
            opt_group, "OneEuro Beta (Lag Scale)", 0.001, 0.08, self.config.get("one_euro_beta"), 0.001, "%s"
        )
        self.beta_slider.configure(command=lambda v: self.save_slider_val("one_euro_beta", v, self.beta_val, "%s"))

        # Separator space
        ctk.CTkFrame(scroll_frame, height=5, fg_color="transparent").pack(pady=5)

        # Reset button
        self.btn_reset = ctk.CTkButton(
            scroll_frame, 
            text="RESTORE FACTORY SETTINGS", 
            font=(FONT_SUBTITLE[0], 12, "bold"),
            fg_color=COLOR_CRIMSON, 
            text_color="#ffffff",
            hover_color=COLOR_CRIMSON_HOVER,
            height=40,
            corner_radius=CORNER_RADIUS,
            command=self.reset_all_settings
        )
        self.btn_reset.pack(fill="x", padx=10, pady=10)

    def create_group_box(self, parent, title_text):
        """Constructs a custom visual card border container."""
        group = ctk.CTkFrame(parent, fg_color=BG_PANEL_ALT, corner_radius=10, border_width=1, border_color="#2c303d")
        group.pack(fill="x", padx=10, pady=10)
        
        lbl_title = ctk.CTkLabel(group, text=title_text, text_color=COLOR_ACCENT, font=FONT_HEADER)
        lbl_title.pack(anchor="w", padx=15, pady=(12, 8))
        
        return group

    def create_slider_row(self, parent, label_text, min_val, max_val, curr_val, step, format_str):
        """Helper to construct a grid layout setting slider."""
        row_frame = ctk.CTkFrame(parent, fg_color="transparent")
        row_frame.pack(fill="x", padx=15, pady=8)

        lbl = ctk.CTkLabel(row_frame, text=label_text, text_color=COLOR_TEXT_MUTED, font=FONT_SUBTITLE)
        lbl.pack(side="left")

        # Trim float values beautifully
        clean_str = f"{curr_val:.3f}".rstrip('0').rstrip('.')
        if clean_str == "":
            clean_str = "0"
            
        val_lbl = ctk.CTkLabel(row_frame, text=format_str % clean_str, text_color="#ffffff", font=FONT_TELEMETRY, width=50)
        val_lbl.pack(side="right", padx=(10, 0))

        slider = ctk.CTkSlider(
            row_frame, 
            from_=min_val, 
            to=max_val,
            number_of_steps=int((max_val - min_val) / step),
            button_color=COLOR_ACCENT,
            button_hover_color=COLOR_ACCENT_HOVER,
            fg_color="#10141d",
            progress_color="#2c303d",
            width=180
        )
        slider.pack(side="right")
        slider.set(curr_val)

        return slider, val_lbl

    def save_slider_val(self, key, value, label_widget, format_str):
        """Updates slider configuration dynamically."""
        self.config.set(key, float(value))
        clean_str = f"{value:.3f}".rstrip('0').rstrip('.')
        if clean_str == "":
            clean_str = "0"
        label_widget.configure(text=format_str % clean_str)

    def save_filter_mode(self, selection):
        mode = "OneEuro" if "OneEuro" in selection else "Kalman"
        self.config.set("filter_mode", mode)

    def save_dominant_hand(self, selection):
        hand = "Right" if "Right" in selection else "Left"
        self.config.set("dominant_hand", hand)

    def reset_all_settings(self):
        """Resets all settings in layout to factory defaults."""
        self.config.reset_to_defaults()
        
        # Reload values into sliders
        self.reload_slider(self.sens_slider, self.sens_val, "sensitivity", "%s x")
        self.reload_slider(self.accel_slider, self.accel_val, "acceleration", "%s x")
        self.reload_slider(self.dead_slider, self.dead_val, "deadzone", "%s px")
        self.reload_slider(self.left_slider, self.left_val, "left_threshold", "%s")
        self.reload_slider(self.right_slider, self.right_val, "right_threshold", "%s")
        self.reload_slider(self.scroll_slider, self.scroll_val, "scroll_threshold", "%s")
        self.reload_slider(self.cutoff_slider, self.cutoff_val, "one_euro_min_cutoff", "%s Hz")
        self.reload_slider(self.beta_slider, self.beta_val, "one_euro_beta", "%s")

        # Combos
        self.filter_combo.set("OneEuro Filter" if self.config.get("filter_mode") == "OneEuro" else "Kalman Filter")
        self.hand_combo.set("Right Hand" if self.config.get("dominant_hand") == "Right" else "Left Hand")

    def reload_slider(self, slider, label_widget, key, format_str):
        curr_val = self.config.get(key)
        slider.set(curr_val)
        clean_str = f"{curr_val:.3f}".rstrip('0').rstrip('.')
        if clean_str == "":
            clean_str = "0"
        label_widget.configure(text=format_str % clean_str)
