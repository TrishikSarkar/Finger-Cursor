# macOS Accessibility Permissions Guide

Because this application uses low-level native macOS Quartz Event Taps (`CGEventPost`) to achieve zero-latency, ultra-smooth mouse movements and native click events, macOS requires that the parent process running the application has **Accessibility Permissions**.

Without these permissions, the cursor might only move inside the application window or fail to execute click gestures.

---

## 🛠️ How to Enable Permissions

Follow these simple steps:

1. **Open macOS System Settings**:
   - Click the Apple logo () in the top-left corner of your screen.
   - Select **System Settings...** (or **System Preferences...** on older versions).

2. **Navigate to Privacy & Security**:
   - Scroll down the left sidebar and select **Privacy & Security**.
   - Click on **Accessibility** in the right-side list.

3. **Add Your Terminal / IDE**:
   - You will see a list of applications allowed to control your computer.
   - Find the terminal app you are using to launch this script (e.g., **Terminal**, **iTerm**, or your editor like **Visual Studio Code**).
   - Toggle the switch next to it to **ON**.
   - *If your terminal is not listed, click the **`+` (Plus)** button at the bottom, enter your macOS password, and add your terminal application from the Applications folder.*

4. **Restart the Terminal**:
   - Close your terminal/editor completely and reopen it.
   - Run the startup script again:
     ```bash
     ./run.sh
     ```

---

## 💡 Troubleshooting

* **Q: Why does the hand skeleton display perfectly but the mouse cursor doesn't move?**
  * **A**: This happens when the application runs successfully, but macOS is blocking the actual mouse event tap. Double-check that your terminal has the switch toggled **ON** in **System Settings > Privacy & Security > Accessibility**.
* **Q: I enabled permissions but it still doesn't control the mouse.**
  * **A**: Sometimes macOS permissions get cached. Toggle the permission switch **OFF** for your terminal, wait 5 seconds, toggle it **ON** again, and restart the terminal.
