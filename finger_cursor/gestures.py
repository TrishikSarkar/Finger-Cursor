import math
import time
import logging

logger = logging.getLogger("VirtualMouse.Gestures")

class GestureState:
    HOVER = "Hover"
    LEFT_CLICK = "Left Click"
    RIGHT_CLICK = "Right Click"
    DRAG = "Drag"
    SCROLL = "Scroll"
    DOUBLE_CLICK = "Double Click"


class GestureRecognizer:
    """
    Decodes hand landmarks into discrete mouse events (hover, click, drag, scroll).
    Uses scale-invariant distances based on hand size to ensure consistency at any depth.
    """
    def __init__(self, left_pinch_threshold=0.15, right_pinch_threshold=0.18, scroll_pinch_threshold=0.16):
        # Configuration thresholds (in scale-normalized units)
        self.left_pinch_threshold = left_pinch_threshold
        self.right_pinch_threshold = right_pinch_threshold
        self.scroll_pinch_threshold = scroll_pinch_threshold
        
        # Debounce and timing properties (in seconds)
        self.click_cooldown = 0.250  # 250ms click debounce
        self.drag_hold_delay = 0.350  # 350ms to transition from click to drag
        self.double_click_window = 0.350  # 350ms window between clicks
        
        # State tracking
        self.left_pinch_start_time = None
        self.is_left_pinched = False
        
        self.right_pinch_start_time = None
        self.is_right_pinched = False
        
        self.scroll_pinch_start_time = None
        self.is_scroll_pinched = False
        self.scroll_anchor_y = None
        
        self.last_left_click_time = 0.0
        self.last_right_click_time = 0.0
        
        # Output states for UI
        self.current_state = GestureState.HOVER

    def calculate_distance_2d(self, pt1, pt2):
        """Calculates 2D Euclidean distance between two MediaPipe landmark dictionary objects."""
        return math.sqrt((pt1['x'] - pt2['x'])**2 + (pt1['y'] - pt2['y'])**2)

    def calculate_distance_3d(self, pt1, pt2):
        """Calculates 3D Euclidean distance including depth."""
        return math.sqrt((pt1['x'] - pt2['x'])**2 + (pt1['y'] - pt2['y'])**2 + (pt1['z'] - pt2['z'])**2)

    def process_hand(self, landmarks):
        """
        Processes 21 MediaPipe landmarks.
        Returns a dictionary containing:
        - 'gesture': The active GestureState
        - 'event_trigger': Specific actions ('click', 'right_click', 'double_click', 'drag_start', 'drag_end', 'scroll')
        - 'scroll_amount': Scroll delta value if scrolling
        """
        now = time.time()
        
        # Landmark indices:
        # WRIST = 0, MIDDLE_FINGER_MCP = 9
        # THUMB_TIP = 4, INDEX_FINGER_TIP = 8, MIDDLE_FINGER_TIP = 12, RING_FINGER_TIP = 16
        wrist = landmarks[0]
        middle_mcp = landmarks[9]
        thumb_tip = landmarks[4]
        index_tip = landmarks[8]
        middle_tip = landmarks[12]
        ring_tip = landmarks[16]

        # 1. Scale Normalization Factor: distance from wrist to middle finger MCP joint.
        # This makes the gesture thresholds distance-invariant (works near or far from camera).
        hand_scale = self.calculate_distance_2d(wrist, middle_mcp)
        if hand_scale < 1e-5:
            hand_scale = 1.0  # Safeguard against division by zero

        # Compute normalized landmark distances
        norm_left_dist = self.calculate_distance_2d(thumb_tip, index_tip) / hand_scale
        norm_right_dist = self.calculate_distance_2d(thumb_tip, middle_tip) / hand_scale
        norm_scroll_dist = self.calculate_distance_2d(thumb_tip, ring_tip) / hand_scale

        results = {
            'gesture': GestureState.HOVER,
            'event_trigger': None,
            'scroll_amount': 0
        }

        # --- GESTURE 1: SCROLL MODE (Thumb + Ring Finger) ---
        if norm_scroll_dist < self.scroll_pinch_threshold:
            if not self.is_scroll_pinched:
                self.is_scroll_pinched = True
                self.scroll_pinch_start_time = now
                self.scroll_anchor_y = index_tip['y']
            
            # Action: Scroll
            results['gesture'] = GestureState.SCROLL
            self.current_state = GestureState.SCROLL
            
            # Compute vertical displacement of the index finger to drive scrolling speed
            if self.scroll_anchor_y is not None:
                dy = index_tip['y'] - self.scroll_anchor_y
                # If displacement exceeds threshold, emit scroll ticks
                # MediaPipe 'y' points down, so negative dy means moving UP, which should scroll UP.
                # Adjust scaling to feel premium
                scroll_factor = 25.0
                if abs(dy) > 0.02:
                    results['event_trigger'] = 'scroll'
                    # Multiply by negative to scroll in natural direction
                    results['scroll_amount'] = int(-dy * scroll_factor)
                    # Smoothly slide the scroll anchor to allow continuous scrolling
                    self.scroll_anchor_y = index_tip['y']
            return results
        else:
            self.is_scroll_pinched = False
            self.scroll_anchor_y = None

        # --- GESTURE 2: RIGHT CLICK (Thumb + Middle Finger) ---
        if norm_right_dist < self.right_pinch_threshold:
            if not self.is_right_pinched:
                self.is_right_pinched = True
                self.right_pinch_start_time = now
                
                # Check for click cooldown
                if now - self.last_right_click_time > self.click_cooldown:
                    results['gesture'] = GestureState.RIGHT_CLICK
                    results['event_trigger'] = 'right_click'
                    self.last_right_click_time = now
                    self.current_state = GestureState.RIGHT_CLICK
                    return results
            results['gesture'] = GestureState.RIGHT_CLICK
            return results
        else:
            self.is_right_pinched = False

        # --- GESTURE 3: LEFT CLICK / DRAG & DROP / DOUBLE CLICK (Thumb + Index Finger) ---
        if norm_left_dist < self.left_pinch_threshold:
            if not self.is_left_pinched:
                # Started pinch
                self.is_left_pinched = True
                self.left_pinch_start_time = now
                results['gesture'] = GestureState.HOVER
            else:
                # Pinch is active. Determine if we transition to Drag or click
                pinch_duration = now - self.left_pinch_start_time
                if pinch_duration > self.drag_hold_delay:
                    # Transition to DRAG mode!
                    results['gesture'] = GestureState.DRAG
                    self.current_state = GestureState.DRAG
                    
                    # If this is the exact frame we transition, trigger drag start
                    if self.current_state != GestureState.DRAG:
                        results['event_trigger'] = 'drag_start'
                else:
                    results['gesture'] = GestureState.HOVER
            return results
        else:
            if self.is_left_pinched:
                # Just released a left pinch!
                self.is_left_pinched = False
                pinch_duration = now - self.left_pinch_start_time
                
                if pinch_duration > self.drag_hold_delay:
                    # Released drag
                    results['gesture'] = GestureState.HOVER
                    results['event_trigger'] = 'drag_end'
                    self.current_state = GestureState.HOVER
                elif now - self.last_left_click_time > self.click_cooldown:
                    # Check for double-click: if this click release is close to the previous click release
                    if now - self.last_left_click_time < self.double_click_window:
                        results['gesture'] = GestureState.DOUBLE_CLICK
                        results['event_trigger'] = 'double_click'
                        self.last_left_click_time = 0.0  # Reset
                        self.current_state = GestureState.DOUBLE_CLICK
                    else:
                        # Standard single left click
                        results['gesture'] = GestureState.LEFT_CLICK
                        results['event_trigger'] = 'click'
                        self.last_left_click_time = now
                        self.current_state = GestureState.LEFT_CLICK
                return results

        # --- GESTURE 4: DEFAULT HOVER ---
        self.current_state = GestureState.HOVER
        return results

    def reset(self):
        """Resets tracking timers and boolean indicators."""
        self.is_left_pinched = False
        self.left_pinch_start_time = None
        self.is_right_pinched = False
        self.right_pinch_start_time = None
        self.is_scroll_pinched = False
        self.scroll_anchor_y = None
        self.current_state = GestureState.HOVER
