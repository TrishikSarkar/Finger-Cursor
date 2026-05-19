# 🖐️ AI Virtual Finger Cursor for macOS

> A premium AI-powered virtual mouse system that transforms your hand into a real-time cursor controller using only the built-in MacBook webcam.

<p align="center">
  <img src="https://img.shields.io/badge/platform-macOS-black?style=for-the-badge&logo=apple">
  <img src="https://img.shields.io/badge/python-3.10+-blue?style=for-the-badge&logo=python">
  <img src="https://img.shields.io/badge/opencv-computer--vision-green?style=for-the-badge">
  <img src="https://img.shields.io/badge/MediaPipe-HandTracking-orange?style=for-the-badge">
  <img src="https://img.shields.io/badge/status-Development-purple?style=for-the-badge">
</p>

---

# ✨ Overview

AI Virtual Finger Cursor is a futuristic hand-tracking mouse system designed for macOS.

Using advanced computer vision, real-time gesture recognition, and professional cursor smoothing algorithms, the application allows users to control the system cursor naturally with finger movements and pinch gestures.

The project focuses heavily on:
- ultra-smooth tracking
- low-latency interaction
- premium cursor physics
- stable gesture detection
- Apple-like user experience

---

# 🎥 Demo Preview

## Cursor Tracking
- Index finger controls cursor movement
- Smooth real-time tracking
- Professional-grade stabilization

## Gesture Controls
| Gesture | Action |
|---|---|
| 👆 Index Finger Movement | Move Cursor |
| 🤏 Thumb + Index Pinch | Left Click |
| ✌️ Index + Middle Pinch | Right Click |
| 🤏 Hold Pinch | Drag & Drop |
| 🔁 Double Pinch | Double Click |
| 🖱️ Scroll Gesture | Vertical Scroll |

---

# 🚀 Features

# 🎯 Professional Cursor Movement
- Real-time finger tracking
- Ultra-smooth cursor physics
- Apple trackpad-inspired acceleration
- Velocity-based smoothing
- Dead-zone stabilization
- Adaptive motion filtering
- Precision mode during slow movement
- Fast screen traversal during rapid movement

---

# 🧠 AI-Powered Hand Tracking
- MediaPipe Hands integration
- 21 hand landmarks detection
- Confidence-based landmark weighting
- Dynamic hand recovery system
- Stable low-light tracking
- Background noise handling

---

# ⚡ Advanced Smoothing System

This project implements multi-layer smoothing algorithms for premium cursor feel.

## Included Filters
- OneEuro Filter
- Kalman Filter
- Motion Interpolation
- Velocity Prediction
- FPS-Adaptive Smoothing

### OneEuro Filter Formula

```math
f_c = f_{c,min} + \beta \cdot |v|
```

```math
\alpha = \frac{1}{1 + \frac{1}{2\pi \cdot f_c \cdot dt}}
```

```math
\hat{x} = \alpha \cdot x + (1 - \alpha) \cdot \hat{x}_{prev}
```

---

# 🏗️ High-Performance Architecture

The application uses a multi-threaded architecture for low-latency processing and stable 30–60 FPS tracking.

---

## 🔄 Processing Pipeline

```text
Camera Worker Thread
        ↓
MediaPipe Hands Inference
        ↓
Extract 21 Hand Landmarks
        ↓
Landmark Confidence Weighting
        ↓
OneEuro / Kalman Filtering
        ↓
Smooth Coordinate Mapping
        ↓
Gesture Processing
        ↓
Quartz macOS Cursor Controller
        ↓
Main PyQt6 UI Thread
        ↓
User Dashboard
```

---

# 🎨 Premium UI

The interface is designed with a futuristic glassmorphism aesthetic.

### UI Features
- Frameless PyQt6 window
- Glassmorphism design
- Live camera preview
- Hand skeleton overlay
- FPS counter
- Gesture status indicators
- Real-time sensitivity tuning
- Calibration wizard
- Neon/glow visual effects

---

# 🖥️ Tech Stack

## Core Technologies
- Python
- OpenCV
- MediaPipe
- PyQt6
- Quartz APIs

## Computer Vision
- MediaPipe Hands
- Landmark Tracking
- Gesture Recognition
- Real-Time Inference

---

# 📂 Project Structure

```bash
finger_cursor/
│
├── __init__.py
├── config.py
├── filters.py
├── gestures.py
├── cursor.py
├── camera.py
│
├── ui/
│   ├── __init__.py
│   ├── styles.py
│   ├── widgets.py
│   └── dashboard.py
│
├── calibration.py
├── requirements.txt
├── install_dependencies.sh
├── run.sh
└── ACCESSIBILITY_GUIDE.md
```

---

# ⚙️ Installation

## 1️⃣ Clone Repository

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
cd YOUR_REPOSITORY
```

---

## 2️⃣ Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

OR:

```bash
chmod +x install_dependencies.sh
./install_dependencies.sh
```

---

# ▶️ Running the Application

```bash
python main.py
```

OR:

```bash
chmod +x run.sh
./run.sh
```

---

# 🔐 macOS Accessibility Permissions

This application requires:
- Camera Access
- Accessibility Permissions

Enable permissions:

```text
System Settings
→ Privacy & Security
→ Accessibility
```

Add:
- Terminal
- Python
- VS Code (if used)

---

# 🎮 Gesture System

| Gesture | Landmarks | Action |
|---|---|---|
| Hover | Index Tip | Cursor Movement |
| Left Click | Thumb ↔ Index | Left Click |
| Right Click | Index ↔ Middle | Right Click |
| Drag | Hold Left Pinch | Drag & Drop |
| Double Click | Double Pinch | Double Click |
| Scroll | Thumb ↔ Ring | Vertical Scroll |

---

# 📈 Performance Goals

| Metric | Target |
|---|---|
| FPS | 30–60 FPS |
| Latency | Ultra Low |
| Tracking Stability | Professional Grade |
| CPU Usage | Optimized |
| Gesture Accuracy | High Precision |

---

# 🧪 Verification & Testing

## Automated Testing
- OneEuro filter variance reduction tests
- Gesture debounce testing
- Landmark confidence validation
- FPS benchmarking

## Manual Testing
- Cursor precision testing
- Desktop interaction tests
- Scroll smoothness testing
- Drag-and-drop reliability
- Low-light tracking verification

---

# 💡 Future Improvements

- Multi-monitor support
- AI adaptive learning
- Gesture customization
- Voice control integration
- 3D hand depth estimation
- Neural motion prediction
- Gaming mode
- Hand profile system

---

# 🧠 Inspiration

Inspired by:
- Apple Trackpad Physics
- AI Gesture Systems
- Human-Computer Interaction Research
- Computer Vision Interfaces
- Futuristic UI/UX Systems

---

# 🌟 Vision

The goal of this project is to create a next-generation touchless interaction system that feels natural, fluid, and production-grade.

This project explores the future of:
- gesture computing
- AI-powered interfaces
- webcam-based interaction
- touchless productivity systems

---

# 🤝 Contributing

Pull requests are welcome.

For major changes:
1. Fork the repository
2. Create a feature branch
3. Commit changes
4. Push changes
5. Open a Pull Request

---

# 📜 License

MIT License

---

# ⭐ Support

If you like this project:

⭐ Star the repository  
🍴 Fork the project  
🚀 Share it with others

---

# 👨‍💻 Author

Made with passion using:
- Computer Vision
- AI Tracking
- Python
- macOS APIs

---

# 🔥 Final Goal

> Create the smoothest webcam-based AI virtual cursor system ever built for macOS.
