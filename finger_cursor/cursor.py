import sys
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("VirtualMouse.Cursor")

# Try importing macOS Quartz bindings
QUARTZ_AVAILABLE = False
try:
    if sys.platform == "darwin":
        import Quartz
        QUARTZ_AVAILABLE = True
        logger.info("macOS Quartz CoreGraphics APIs loaded successfully.")
    else:
        logger.warning(f"Platform is '{sys.platform}'. macOS Quartz APIs not available.")
except ImportError as e:
    logger.warning(f"Failed to import PyObjC Quartz: {e}. Falling back to PyAutoGUI.")

import pyautogui
pyautogui.FAILSAFE = False  # Dynamic control; handle ourselves


class macOSCursorController:
    """Controls the macOS system cursor natively via Quartz CoreGraphics for high performance."""
    def __init__(self):
        self.quartz_active = QUARTZ_AVAILABLE
        self.screen_width, self.screen_height = self.get_screen_resolution()
        logger.info(f"Initialized cursor controller. Target resolution: {self.screen_width}x{self.screen_height}")

    def get_screen_resolution(self):
        """Gets current primary screen bounds using Quartz, falls back to PyAutoGUI."""
        if self.quartz_active:
            try:
                display_id = Quartz.CGMainDisplayID()
                rect = Quartz.CGDisplayBounds(display_id)
                width = int(rect.size.width)
                height = int(rect.size.height)
                return width, height
            except Exception as e:
                logger.error(f"Failed to fetch resolution from Quartz: {e}")
        
        # PyAutoGUI fallback
        w, h = pyautogui.size()
        return w, h

    def get_position(self):
        """Gets the current cursor coordinates (x, y) on the screen."""
        if self.quartz_active:
            try:
                # Create a dummy event to read current coordinates
                event = Quartz.CGEventCreate(None)
                loc = Quartz.CGEventGetLocation(event)
                return loc.x, loc.y
            except Exception as e:
                logger.error(f"Quartz get_position error: {e}")

        # PyAutoGUI fallback
        x, y = pyautogui.position()
        return float(x), float(y)

    def move_to(self, x, y):
        """
        Natively moves the system cursor to absolute coordinate (x, y).
        Takes care of clipping to screen boundaries.
        """
        # Clamp to screen bounds
        x = max(0.0, min(float(x), float(self.screen_width - 1)))
        y = max(0.0, min(float(y), float(self.screen_height - 1)))

        if self.quartz_active:
            try:
                event = Quartz.CGEventCreateMouseEvent(
                    None, 
                    Quartz.kCGEventMouseMoved, 
                    (x, y), 
                    Quartz.kCGMouseButtonLeft
                )
                Quartz.CGEventPost(Quartz.kCGHIDEventTap, event)
                return
            except Exception as e:
                logger.error(f"Quartz move_to error: {e}")
        
        # PyAutoGUI fallback
        pyautogui.moveTo(int(x), int(y))

    def move_rel(self, dx, dy):
        """Moves the mouse relative to its current position."""
        cx, cy = self.get_position()
        self.move_to(cx + dx, cy + dy)

    def left_down(self, x=None, y=None):
        """Sends native Left Mouse Down (click hold)."""
        if x is None or y is None:
            x, y = self.get_position()

        if self.quartz_active:
            try:
                event = Quartz.CGEventCreateMouseEvent(
                    None, 
                    Quartz.kCGEventLeftMouseDown, 
                    (x, y), 
                    Quartz.kCGMouseButtonLeft
                )
                Quartz.CGEventPost(Quartz.kCGHIDEventTap, event)
                return
            except Exception as e:
                logger.error(f"Quartz left_down error: {e}")

        pyautogui.mouseDown(button='left')

    def left_up(self, x=None, y=None):
        """Sends native Left Mouse Up (click release)."""
        if x is None or y is None:
            x, y = self.get_position()

        if self.quartz_active:
            try:
                event = Quartz.CGEventCreateMouseEvent(
                    None, 
                    Quartz.kCGEventLeftMouseUp, 
                    (x, y), 
                    Quartz.kCGMouseButtonLeft
                )
                Quartz.CGEventPost(Quartz.kCGHIDEventTap, event)
                return
            except Exception as e:
                logger.error(f"Quartz left_up error: {e}")

        pyautogui.mouseUp(button='left')

    def drag_to(self, x, y):
        """Sends native Mouse Drag event (moving cursor while Left Mouse Down is active)."""
        x = max(0.0, min(float(x), float(self.screen_width - 1)))
        y = max(0.0, min(float(y), float(self.screen_height - 1)))

        if self.quartz_active:
            try:
                event = Quartz.CGEventCreateMouseEvent(
                    None, 
                    Quartz.kCGEventLeftMouseDragged, 
                    (x, y), 
                    Quartz.kCGMouseButtonLeft
                )
                Quartz.CGEventPost(Quartz.kCGHIDEventTap, event)
                return
            except Exception as e:
                logger.error(f"Quartz drag_to error: {e}")

        pyautogui.moveTo(int(x), int(y))

    def click(self, x=None, y=None):
        """Sends a complete native Left Click event (Press + Release)."""
        if x is None or y is None:
            x, y = self.get_position()
        self.left_down(x, y)
        self.left_up(x, y)

    def double_click(self, x=None, y=None):
        """Sends a true native double click (sets click count state = 2 to ensure OS registration)."""
        if x is None or y is None:
            x, y = self.get_position()

        if self.quartz_active:
            try:
                # First click down
                event = Quartz.CGEventCreateMouseEvent(None, Quartz.kCGEventLeftMouseDown, (x, y), Quartz.kCGMouseButtonLeft)
                Quartz.CGEventSetIntegerValueField(event, Quartz.kCGMouseEventClickState, 1)
                Quartz.CGEventPost(Quartz.kCGHIDEventTap, event)

                # First click up
                event = Quartz.CGEventCreateMouseEvent(None, Quartz.kCGEventLeftMouseUp, (x, y), Quartz.kCGMouseButtonLeft)
                Quartz.CGEventSetIntegerValueField(event, Quartz.kCGMouseEventClickState, 1)
                Quartz.CGEventPost(Quartz.kCGHIDEventTap, event)

                # Second click down
                event = Quartz.CGEventCreateMouseEvent(None, Quartz.kCGEventLeftMouseDown, (x, y), Quartz.kCGMouseButtonLeft)
                Quartz.CGEventSetIntegerValueField(event, Quartz.kCGMouseEventClickState, 2)
                Quartz.CGEventPost(Quartz.kCGHIDEventTap, event)

                # Second click up
                event = Quartz.CGEventCreateMouseEvent(None, Quartz.kCGEventLeftMouseUp, (x, y), Quartz.kCGMouseButtonLeft)
                Quartz.CGEventSetIntegerValueField(event, Quartz.kCGMouseEventClickState, 2)
                Quartz.CGEventPost(Quartz.kCGHIDEventTap, event)
                return
            except Exception as e:
                logger.error(f"Quartz double_click error: {e}")

        pyautogui.doubleClick(int(x), int(y))

    def right_click(self, x=None, y=None):
        """Sends a complete native Right Click event (Right Press + Right Release)."""
        if x is None or y is None:
            x, y = self.get_position()

        if self.quartz_active:
            try:
                # Right down
                event_down = Quartz.CGEventCreateMouseEvent(
                    None, 
                    Quartz.kCGEventRightMouseDown, 
                    (x, y), 
                    Quartz.kCGMouseButtonRight
                )
                # Right up
                event_up = Quartz.CGEventCreateMouseEvent(
                    None, 
                    Quartz.kCGEventRightMouseUp, 
                    (x, y), 
                    Quartz.kCGMouseButtonRight
                )
                Quartz.CGEventPost(Quartz.kCGHIDEventTap, event_down)
                Quartz.CGEventPost(Quartz.kCGHIDEventTap, event_up)
                return
            except Exception as e:
                logger.error(f"Quartz right_click error: {e}")

        pyautogui.rightClick(int(x), int(y))

    def scroll(self, scroll_y):
        """Sends native scroll wheel events (positive for up, negative for down)."""
        if self.quartz_active:
            try:
                # scroll_y represents the number of lines.
                # kCGScrollEventUnitLine represents scroll unit by lines.
                event = Quartz.CGEventCreateScrollWheelEvent(
                    None, 
                    Quartz.kCGScrollEventUnitLine, 
                    1, 
                    int(scroll_y)
                )
                Quartz.CGEventPost(Quartz.kCGHIDEventTap, event)
                return
            except Exception as e:
                logger.error(f"Quartz scroll error: {e}")

        pyautogui.scroll(int(scroll_y))
