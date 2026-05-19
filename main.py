import sys
import logging
import customtkinter as ctk
from finger_cursor.ui.main_window import MainWindow

# Initialize system loggers
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("VirtualMouse.Main")

def main():
    logger.info("Initializing Premium macOS Virtual Mouse Application (CustomTkinter Engine)...")
    import platform
    logger.info(f"OS Platform: {platform.platform()}")
    logger.info(f"Processor Architecture: {platform.machine()}")
    logger.info(f"Python version string: {sys.version}")
    logger.info(f"Running Python interpreter: {sys.executable}")
    
    # Track down the exact module loader path of mediapipe
    try:
        import os
        import mediapipe as mp
        mp_path = getattr(mp, '__file__', 'UNKNOWN')
        logger.info(f"MediaPipe loaded successfully from: {mp_path}")
        if mp_path != 'UNKNOWN':
            mp_dir = os.path.dirname(mp_path)
            logger.info(f"MediaPipe folder contents: {os.listdir(mp_dir)}")
            python_dir = os.path.join(mp_dir, "python")
            if os.path.exists(python_dir):
                logger.info(f"MediaPipe/python folder contents: {os.listdir(python_dir)}")
            else:
                logger.error("MediaPipe/python directory DOES NOT EXIST physically on disk!")
    except Exception as e:
        logger.exception("Failed to import mediapipe base module or inspect folder:")

    logger.info(f"Active sys.path search layers:")
    for path in sys.path:
        logger.info(f"  -> {path}")
    
    # Configure CustomTkinter global presets
    ctk.set_appearance_mode("Dark")      # Sleek default dark mode
    ctk.set_default_color_theme("blue")   # Deep blue base theme
    
    # Initialize and render Main App window
    app = MainWindow()
    
    # Run Tkinter mainloop execution thread
    logger.info("CustomTkinter application mainloop running.")
    app.mainloop()

if __name__ == "__main__":
    main()
