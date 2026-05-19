import time
import cv2
import numpy as np
import logging
import threading
import math
import sys

from finger_cursor.cursor import macOSCursorController
from finger_cursor.filters import OneEuroFilter2D, KalmanFilter2D, MousePhysicsEngine
from finger_cursor.gestures import GestureRecognizer, GestureState

logger = logging.getLogger("VirtualMouse.Camera")

class CameraWorker:
    """
    Background worker running on a standard Python threading.Thread.
    - Captures frames from the webcam.
    - Runs MediaPipe hand-landmark inference.
    - Filters and smooths coordinates.
    - Moves screen cursor natively using macOS Quartz.
    - Exposes latest frames and stats thread-safely for the CustomTkinter GUI.
    """
    def __init__(self, config):
        self.config = config
        self.running = False
        self.thread = None
        
        # Core engines
        self.cursor_controller = macOSCursorController()
        self.gesture_recognizer = GestureRecognizer()
        self.physics_engine = MousePhysicsEngine()
        
        # Smoothing filters
        self.one_euro_filter = OneEuroFilter2D()
        self.kalman_filter = KalmanFilter2D()
        
        # MediaPipe references
        import mediapipe as mp
        try:
            import mediapipe.solutions.hands as mp_hands
            self.mp_hands = mp.solutions.hands
        except Exception as e:
            logger.exception("CRITICAL: Primary import of mediapipe.solutions.hands failed. Real traceback:")
            try:
                from mediapipe.python.solutions import hands as mp_hands
                self.mp_hands = mp_hands
                logger.info("SUCCESS: Loaded hands using python.solutions fallback.")
            except Exception as e2:
                logger.exception("CRITICAL: Fallback import also failed:")
                raise e
        
        # Performance indicators
        self.fps = 0.0
        
        # Thread-safe shared properties
        self.latest_frame = None  # RGB OpenCV image matrix
        self.latest_data = None   # Dictionary of telemetry statistics
        
        self.lock = threading.Lock()

    def start(self):
        """Starts the background processing thread."""
        if self.running:
            return
            
        # 1. Proactively probe macOS webcam indices on the MAIN THREAD
        # This is strictly required by Apple to trigger the permission dialog!
        self.cap = None
        for camera_idx in [0, 1, 2]:
            logger.info(f"Probing webcam device index {camera_idx} using AVFoundation (Main Thread)...")
            cap = cv2.VideoCapture(camera_idx, cv2.CAP_AVFOUNDATION)
            if cap.isOpened():
                cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                self.cap = cap
                logger.info(f"Successfully bound camera index {camera_idx}!")
                break
            else:
                cap.release()
                
        if self.cap is None:
            logger.error("Error: Could not open any webcam device. Ensure camera access is allowed in System Preferences.")
            return

        self.running = True
        self.thread = threading.Thread(target=self.run_loop, daemon=True)
        self.thread.start()
        logger.info("Camera tracking thread started successfully.")

    def stop(self):
        """Safely stops the background tracking thread."""
        self.running = False
        if self.thread:
            self.thread.join(timeout=1.0)
            self.thread = None
        logger.info("Camera tracking thread stopped successfully.")

    def run_loop(self):
        """Webcam capture and inference pipeline loop."""
        try:
            if self.cap is None:
                self.running = False
                return

            # 2. Set up MediaPipe Hands pipeline
            with self.mp_hands.Hands(
                max_num_hands=1,
                model_complexity=1,
                min_detection_confidence=float(self.config.get("detection_confidence", 0.7)),
                min_tracking_confidence=float(self.config.get("tracking_confidence", 0.7))
            ) as hands:

                last_fps_time = time.time()
                frame_count = 0
                drag_active = False

                while self.running:
                    ret, frame = self.cap.read()
                    if not ret:
                        time.sleep(0.01)
                        continue

                    # Mirror the frame horizontally for natural view
                    frame = cv2.flip(frame, 1)
                    h, w, c = frame.shape

                    # Convert BGR to RGB for MediaPipe
                    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    
                    # Inference
                    results = hands.process(rgb_frame)
                    
                    # Telemetry diagnostics payload
                    tracking_data = {
                        'fps': self.fps,
                        'gesture': GestureState.HOVER,
                        'hand_present': False,
                        'index_coords': (0.0, 0.0),
                        'cursor_coords': (0.0, 0.0),
                        'pinch_dist_left': 0.0,
                        'pinch_dist_right': 0.0
                    }

                    if results.multi_hand_landmarks:
                        hand_landmarks = results.multi_hand_landmarks[0]
                        tracking_data['hand_present'] = True
                        
                        # Convert to list of coordinates
                        landmarks_list = [{'x': lm.x, 'y': lm.y, 'z': lm.z} for lm in hand_landmarks.landmark]

                        # Index Finger Tip is tracking anchor
                        index_tip = hand_landmarks.landmark[8]
                        tracking_data['index_coords'] = (index_tip.x, index_tip.y)
                        
                        # Bounding Box mapping
                        # Bounding Box mapping
                        x_min, x_max = self.config.get("active_box_x", (0.25, 0.75))
                        y_min, y_max = self.config.get("active_box_y", (0.25, 0.70))
                        
                        x_denom = (x_max - x_min) if abs(x_max - x_min) > 1e-5 else 1e-5
                        y_denom = (y_max - y_min) if abs(y_max - y_min) > 1e-5 else 1e-5
                        
                        norm_x = (index_tip.x - x_min) / x_denom
                        norm_y = (index_tip.y - y_min) / y_denom
                        
                        norm_x = max(0.0, min(norm_x, 1.0))
                        norm_y = max(0.0, min(norm_y, 1.0))
                        
                        target_screen_x = norm_x * self.cursor_controller.screen_width
                        target_screen_y = norm_y * self.cursor_controller.screen_height

                        # Noise smoothing filtering
                        filter_mode = self.config.get("filter_mode", "OneEuro")
                        if filter_mode == "OneEuro":
                            self.one_euro_filter.update_params(
                                min_cutoff=self.config.get("one_euro_min_cutoff", 0.8),
                                beta=self.config.get("one_euro_beta", 0.015)
                            )
                            smooth_x, smooth_y = self.one_euro_filter(target_screen_x, target_screen_y)
                        elif filter_mode == "Kalman":
                            smooth_x, smooth_y = self.kalman_filter.update(target_screen_x, target_screen_y)
                        else:
                            smooth_x, smooth_y = target_screen_x, target_screen_y

                        tracking_data['cursor_coords'] = (smooth_x, smooth_y)

                        # Process Pinch & Gestures
                        self.gesture_recognizer.left_pinch_threshold = self.config.get("left_threshold", 0.15)
                        self.gesture_recognizer.right_pinch_threshold = self.config.get("right_threshold", 0.18)
                        self.gesture_recognizer.scroll_pinch_threshold = self.config.get("scroll_threshold", 0.16)
                        
                        gesture_results = self.gesture_recognizer.process_hand(landmarks_list)
                        active_gesture = gesture_results['gesture']
                        event_trigger = gesture_results['event_trigger']
                        
                        tracking_data['gesture'] = active_gesture
                        
                        # Compute live pinch ranges
                        wrist = hand_landmarks.landmark[0]
                        middle_mcp = hand_landmarks.landmark[9]
                        hand_size = math.sqrt((wrist.x - middle_mcp.x)**2 + (wrist.y - middle_mcp.y)**2)
                        if hand_size > 0:
                            thumb_tip = hand_landmarks.landmark[4]
                            index_tip_pt = hand_landmarks.landmark[8]
                            middle_tip = hand_landmarks.landmark[12]
                            tracking_data['pinch_dist_left'] = math.sqrt((thumb_tip.x - index_tip_pt.x)**2 + (thumb_tip.y - index_tip_pt.y)**2) / hand_size
                            tracking_data['pinch_dist_right'] = math.sqrt((index_tip_pt.x - middle_tip.x)**2 + (index_tip_pt.y - middle_tip.y)**2) / hand_size

                        # Dispatch Quartz Mouse Coordinates & Clicks
                        tracking_enabled = self.config.get("tracking_enabled", True)
                        if tracking_enabled:
                            self.physics_engine.sensitivity = self.config.get("sensitivity", 1.2)
                            self.physics_engine.deadzone = self.config.get("deadzone", 0.8)
                            self.physics_engine.accel_factor = self.config.get("acceleration", 1.4)

                            if active_gesture == GestureState.DRAG:
                                if not drag_active:
                                    self.cursor_controller.left_down(smooth_x, smooth_y)
                                    drag_active = True
                                self.cursor_controller.drag_to(smooth_x, smooth_y)
                            else:
                                if drag_active:
                                    self.cursor_controller.left_up(smooth_x, smooth_y)
                                    drag_active = False
                                
                                if active_gesture != GestureState.SCROLL:
                                    dx, dy = self.physics_engine.process(smooth_x, smooth_y)
                                    if abs(dx) > 0.01 or abs(dy) > 0.01:
                                        self.cursor_controller.move_rel(dx, dy)

                            if event_trigger == 'click':
                                self.cursor_controller.click(smooth_x, smooth_y)
                            elif event_trigger == 'double_click':
                                self.cursor_controller.double_click(smooth_x, smooth_y)
                            elif event_trigger == 'right_click':
                                self.cursor_controller.right_click(smooth_x, smooth_y)
                            elif event_trigger == 'scroll':
                                self.cursor_controller.scroll(gesture_results['scroll_amount'])

                        # Draw Cybernetic Neon skeleton on frame
                        self._draw_cybernetic_hud(frame, hand_landmarks, active_gesture, x_min, x_max, y_min, y_max, w, h)
                    else:
                        # Hand not found; reset tracking math
                        self.physics_engine.reset()
                        self.gesture_recognizer.reset()
                        self.kalman_filter.initialized = False
                        
                        if drag_active:
                            self.cursor_controller.left_up()
                            drag_active = False
                        
                        cv2.putText(frame, "SCANNING FOR HAND...", (30, 50),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 180, 255), 2)
                        
                        # Bounding box red guidelines
                        x_min, x_max = self.config.get("active_box_x", (0.25, 0.75))
                        y_min, y_max = self.config.get("active_box_y", (0.25, 0.70))
                        cv2.rectangle(frame, (int(x_min * w), int(y_min * h)), (int(x_max * w), int(y_max * h)), (0, 0, 150), 2)

                    # Draw Overlay stats
                    self._draw_stats_card(frame, tracking_data)

                    # Thread-Safe write to shared state (RGB)
                    rgb_out = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    
                    with self.lock:
                        self.latest_frame = rgb_out
                        self.latest_data = tracking_data.copy()

                    # Calculate FPS
                    frame_count += 1
                    now = time.time()
                    if now - last_fps_time >= 1.0:
                        self.fps = frame_count / (now - last_fps_time)
                        frame_count = 0
                        last_fps_time = now

                # End of tracking loop
        except Exception as e:
            logger.exception(f"CRITICAL ERROR in webcam processing thread: {e}")
            self.running = False
        finally:
            if hasattr(self, 'cap') and self.cap is not None:
                self.cap.release()
                self.cap = None

    def _draw_cybernetic_hud(self, frame, landmarks, gesture, x_min, x_max, y_min, y_max, w, h):
        """Overlay joints connections skeleton on camera feed."""
        cv2.rectangle(frame, (int(x_min * w), int(y_min * h)), (int(x_max * w), int(y_max * h)), (255, 255, 0), 2)
        cv2.putText(frame, "ACTIVE CONTROLS BOUNDARY", (int(x_min * w), int(y_min * h) - 8),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 0), 1)

        # Connective neon glow styles depending on state
        color = (255, 255, 0)  # default Cyan
        if gesture == GestureState.LEFT_CLICK or gesture == GestureState.DOUBLE_CLICK:
            color = (0, 255, 0)
        elif gesture == GestureState.RIGHT_CLICK:
            color = (255, 0, 255)
        elif gesture == GestureState.DRAG:
            color = (0, 255, 255)
        elif gesture == GestureState.SCROLL:
            color = (0, 0, 255)

        # Joint connections
        connections = [(0, 1), (1, 2), (2, 3), (3, 4),
                       (0, 5), (5, 6), (6, 7), (7, 8),
                       (5, 9), (9, 10), (10, 11), (11, 12),
                       (9, 13), (13, 14), (14, 15), (15, 16),
                       (13, 17), (17, 18), (18, 19), (19, 20), (0, 17)]
        
        for start, end in connections:
            p1 = landmarks.landmark[start]
            p2 = landmarks.landmark[end]
            cv2.line(frame, (int(p1.x * w), int(p1.y * h)), (int(p2.x * w), int(p2.y * h)), color, 1)

        # Draw glowing joint tips
        for idx, lm in enumerate(landmarks.landmark):
            cx, cy = int(lm.x * w), int(lm.y * h)
            if idx in [4, 8, 12, 16]:
                cv2.circle(frame, (cx, cy), 8, color, -1)
                cv2.circle(frame, (cx, cy), 10, (255, 255, 255), 1)
            else:
                cv2.circle(frame, (cx, cy), 3, (255, 255, 255), -1)

    def _draw_stats_card(self, frame, data):
        """Draws overlay stats card on the frame."""
        h, w, c = frame.shape
        card_w, card_h = 240, 130
        x_offset = w - card_w - 15
        y_offset = 15

        # Create transparent overlay box
        overlay = frame.copy()
        cv2.rectangle(overlay, (x_offset, y_offset), (x_offset + card_w, y_offset + card_h), (30, 20, 20), -1)
        cv2.addWeighted(overlay, 0.45, frame, 0.55, 0, frame)

        cv2.rectangle(frame, (x_offset, y_offset), (x_offset + card_w, y_offset + card_h), (255, 100, 0), 1)
        cv2.putText(frame, "TELEMETRY OVERLAY", (x_offset + 12, y_offset + 18),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 100, 0), 1)

        cv2.putText(frame, f"FPS: {data['fps']:.1f}", (x_offset + 12, y_offset + 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)
        
        gesture_color = (255, 255, 255)
        if data['gesture'] != GestureState.HOVER:
            gesture_color = (0, 255, 0) if "Click" in data['gesture'] else (255, 0, 255)
            
        cv2.putText(frame, f"GESTURE: {data['gesture'].upper()}", (x_offset + 12, y_offset + 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, gesture_color, 1)

        cv2.putText(frame, f"LEFT PINCH: {data['pinch_dist_left']:.2f}", (x_offset + 12, y_offset + 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
        
        cv2.putText(frame, f"RIGHT PINCH: {data['pinch_dist_right']:.2f}", (x_offset + 12, y_offset + 100),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
