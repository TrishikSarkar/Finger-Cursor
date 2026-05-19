import json
import os
import logging

logger = logging.getLogger("VirtualMouse.Config")

class ConfigManager:
    """Manages application settings persistently in a JSON file."""
    def __init__(self, filename="config.json"):
        self.filename = filename
        self.defaults = {
            "tracking_enabled": True,
            "filter_mode": "OneEuro",  # OneEuro or Kalman
            "sensitivity": 1.2,
            "acceleration": 1.4,
            "deadzone": 0.8,
            "left_threshold": 0.15,
            "right_threshold": 0.18,
            "scroll_threshold": 0.16,
            "one_euro_min_cutoff": 0.8,
            "one_euro_beta": 0.015,
            "active_box_x": [0.25, 0.75],
            "active_box_y": [0.25, 0.70],
            "dominant_hand": "Right",
            "detection_confidence": 0.7,
            "tracking_confidence": 0.7
        }
        self.data = self.defaults.copy()
        self.load()

    def load(self):
        """Loads settings from JSON, merging with defaults if values are missing."""
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r') as f:
                    saved_data = json.load(f)
                    # Merge with defaults to ensure backward-compatibility
                    for k, v in self.defaults.items():
                        self.data[k] = saved_data.get(k, v)
                logger.info(f"Loaded configuration settings from '{self.filename}'.")
            except Exception as e:
                logger.error(f"Error reading configuration file: {e}. Restoring defaults.")
                self.data = self.defaults.copy()
        else:
            logger.info("Configuration file not found. Initialized default settings.")
            self.save()

    def save(self):
        """Saves current settings securely to JSON."""
        try:
            with open(self.filename, 'w') as f:
                json.dump(self.data, f, indent=4)
            logger.info(f"Successfully saved configuration settings to '{self.filename}'.")
        except Exception as e:
            logger.error(f"Failed to write configuration to file: {e}")

    def get(self, key, fallback=None):
        """Retrieves a config value."""
        return self.data.get(key, fallback if fallback is not None else self.defaults.get(key))

    def set(self, key, value):
        """Updates a config value and saves it."""
        self.data[key] = value
        self.save()

    def reset_to_defaults(self):
        """Resets all settings back to pristine factory values."""
        self.data = self.defaults.copy()
        self.save()
        logger.info("Configuration reset back to system defaults.")
