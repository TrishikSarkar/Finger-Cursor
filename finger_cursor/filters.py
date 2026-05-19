import math
import numpy as np
import time

class LowPassFilter:
    """A simple 1D low pass filter."""
    def __init__(self, alpha=0.5, init_val=0.0):
        self.y = init_val
        self.alpha = alpha
        self.initialized = False

    def __call__(self, x, alpha=None):
        if alpha is not None:
            self.alpha = alpha
        if not self.initialized:
            self.y = x
            self.initialized = True
        else:
            self.y = self.alpha * x + (1.0 - self.alpha) * self.y
        return self.y


class OneEuroFilter:
    """
    OneEuroFilter for low-latency real-time hand landmark tracking.
    Dynamically adjusts filtering based on movement speed:
    - High speed: low filtering (minimum lag/latency).
    - Low speed: high filtering (eliminates human hand jitter).
    """
    def __init__(self, t0=None, x0=0.0, min_cutoff=1.0, beta=0.007, d_cutoff=1.0):
        self.min_cutoff = min_cutoff
        self.beta = beta
        self.d_cutoff = d_cutoff
        self.x_filt = LowPassFilter(init_val=x0)
        self.dx_filt = LowPassFilter(init_val=0.0)
        self.t_prev = t0 if t0 is not None else time.time()

    def __call__(self, t, x):
        dt = t - self.t_prev
        if dt <= 0:
            return self.x_filt.y

        # Estimate derivative (velocity)
        dx = (x - self.x_filt.y) / dt
        edx = self.dx_filt(dx, alpha=self._alpha(dt, self.d_cutoff))
        
        # Determine dynamic cutoff frequency based on velocity
        cutoff = self.min_cutoff + self.beta * abs(edx)
        
        # Filter and update value
        rx = self.x_filt(x, alpha=self._alpha(dt, cutoff))
        self.t_prev = t
        return rx

    def _alpha(self, dt, cutoff):
        tau = 1.0 / (2 * math.pi * cutoff)
        return 1.0 / (1.0 + tau / dt)


class OneEuroFilter2D:
    """Helper to apply OneEuroFilter on X and Y coordinates simultaneously."""
    def __init__(self, min_cutoff=1.0, beta=0.007, d_cutoff=1.0):
        t0 = time.time()
        self.x_filter = OneEuroFilter(t0, 0.0, min_cutoff, beta, d_cutoff)
        self.y_filter = OneEuroFilter(t0, 0.0, min_cutoff, beta, d_cutoff)

    def __call__(self, x, y):
        t = time.time()
        rx = self.x_filter(t, x)
        ry = self.y_filter(t, y)
        return rx, ry

    def update_params(self, min_cutoff, beta):
        self.x_filter.min_cutoff = min_cutoff
        self.y_filter.min_cutoff = min_cutoff
        self.x_filter.beta = beta
        self.y_filter.beta = beta


class KalmanFilter2D:
    """
    A 2D Kalman Filter that models position and velocity: State vector X = [x, y, vx, vy]^T.
    Provides predictive smooth positioning and maintains continuity during brief frames loss.
    """
    def __init__(self, process_noise=1e-3, measurement_noise=1e-2):
        self.dt = 0.033  # Initial guess (30 FPS)
        
        # State vector: [x, y, vx, vy]^T
        self.x = np.zeros((4, 1))
        
        # State transition matrix
        self.A = np.array([
            [1, 0, self.dt, 0],
            [0, 1, 0, self.dt],
            [0, 0, 1, 0],
            [0, 0, 0, 1]
        ])
        
        # Measurement matrix (we only observe x and y directly)
        self.H = np.array([
            [1, 0, 0, 0],
            [0, 1, 0, 0]
        ])
        
        # Process noise covariance
        self.Q = np.eye(4) * process_noise
        
        # Measurement noise covariance
        self.R = np.eye(2) * measurement_noise
        
        # Error covariance matrix
        self.P = np.eye(4) * 1.0
        
        self.initialized = False
        self.last_time = time.time()

    def update(self, z_x, z_y):
        t = time.time()
        dt = t - self.last_time
        self.last_time = t
        
        if dt <= 0:
            dt = 0.001
            
        # Update dt in transition matrix
        self.A[0, 2] = dt
        self.A[1, 3] = dt
        
        z = np.array([[z_x], [z_y]])
        
        if not self.initialized:
            self.x = np.array([[z_x], [z_y], [0.0], [0.0]])
            self.initialized = True
            return z_x, z_y

        # Predict phase
        self.x = np.dot(self.A, self.x)
        self.P = np.dot(np.dot(self.A, self.P), self.A.T) + self.Q

        # Update phase
        S = np.dot(np.dot(self.H, self.P), self.H.T) + self.R
        K = np.dot(np.dot(self.P, self.H.T), np.linalg.inv(S))
        
        y = z - np.dot(self.H, self.x) # Innovation
        self.x = self.x + np.dot(K, y)
        
        self.P = np.dot((np.eye(4) - np.dot(K, self.H)), self.P)
        
        return float(self.x[0, 0]), float(self.x[1, 0])

    def predict_only(self):
        """Predict next position in case of missing frame."""
        t = time.time()
        dt = t - self.last_time
        self.last_time = t
        
        self.A[0, 2] = dt
        self.A[1, 3] = dt
        
        self.x = np.dot(self.A, self.x)
        return float(self.x[0, 0]), float(self.x[1, 0])


class MousePhysicsEngine:
    """
    Applies Deadbands, non-linear MacOS-like Trackpad Acceleration, 
    and adaptive smoothing to filtered screen coordinates.
    """
    def __init__(self, deadzone=0.5, sensitivity=1.0, accel_factor=1.2):
        self.deadzone = deadzone  # Pixels
        self.sensitivity = sensitivity
        self.accel_factor = accel_factor
        self.prev_x = None
        self.prev_y = None

    def process(self, target_x, target_y):
        """
        Translates raw target screen coordinates using deadbands and acceleration.
        Returns the delta movement (dx, dy) to apply to the cursor.
        """
        if self.prev_x is None or self.prev_y is None:
            self.prev_x = target_x
            self.prev_y = target_y
            return 0.0, 0.0

        # Compute delta movement
        dx = target_x - self.prev_x
        dy = target_y - self.prev_y
        
        # 1. Apply dead-zone stabilization
        distance = math.sqrt(dx**2 + dy**2)
        if distance < self.deadzone:
            # Finger is practically still; don't drift or shake
            return 0.0, 0.0

        # 2. Apply dynamic non-linear acceleration (macOS Trackpad style)
        # Slow movements: small speed -> lower multiplier (gives sub-pixel high precision)
        # Fast movements: large speed -> higher multiplier (quick sweeps across display)
        speed = distance
        
        # Trackpad curve: scale = sensitivity * (1 + coef * speed^power)
        # Here we use an exponential growth curve for natural acceleration
        accel_scale = self.sensitivity * (1.0 + 0.15 * (speed ** 0.6) * self.accel_factor)
        
        scaled_dx = dx * accel_scale
        scaled_dy = dy * accel_scale

        # Update tracking anchors
        self.prev_x = target_x
        self.prev_y = target_y
        
        return scaled_dx, scaled_dy

    def reset(self):
        self.prev_x = None
        self.prev_y = None
