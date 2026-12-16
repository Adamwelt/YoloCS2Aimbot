import torch
import mss
import cv2
import numpy as np
import win32gui
import tkinter as tk
import win32api
import win32con
import threading
import time
import math
import ctypes
from ctypes import wintypes
from ultralytics import YOLO

# --- Configuration ---
# REPLACE THIS: Import your actual settings module or define variables directly
# Example: import config as files
# For this fix, we define dummy values if the module is missing
try:
    import files  # Ensure you have a file named files.py in the same directory
except ImportError:
    print("Warning: 'files' module not found. Using default sensitivity.")
    class DummyFiles:
        @staticmethod
        def game_setting():
            return 1.0, None # Returns sensitivity, _
    files = DummyFiles()

capture_width = 250
capture_height = 300
fov_radius = 100

# Global State
latest_results = None
latest_target = None
target_lock = threading.Lock()
center_x = 0
center_y = 0
width = 0
height = 0
left = 0
top = 0

def load_model():
    """Loads the YOLO model based on GPU availability."""
    if torch.cuda.is_available():
        # Remove 'task' argument; it is not valid for YOLO() constructor
        model = YOLO("yolov10s_cs2.engine")
        print("Using PyTorch GPU (.engine)")
    else:
        model = YOLO("yolov8n.pt")
        print("Using PyTorch CPU (.pt)")
    
    # Warmup
    dummy = np.zeros((capture_height, capture_width, 3), dtype=np.uint8)
    for _ in range(3):
        model(dummy, imgsz=320, verbose=False)
    print("Model warmed up")
    return model

def get_cs2_screen():
    """Finds CS2 window and updates global coordinates."""
    global left, top, width, height, right, bottom
    hwnd = win32gui.FindWindow(None, "Counter-Strike 2")
    if hwnd == 0:
        raise Exception("CS2 window not found")
    
    left, top = win32gui.ClientToScreen(hwnd, (0, 0))
    # GetClientRect returns (left, top, right, bottom) relative to client area
    rect = win32gui.GetClientRect(hwnd)
    right = rect[2]
    bottom = rect[3]
    
    width = right
    height = bottom

def create_overlay():
    """Creates the transparent tkinter overlay."""
    global center_x, center_y
    center_x = width // 2
    center_y = height // 2

    root = tk.Tk()
    root.overrideredirect(True)
    root.geometry(f"{width}x{height}+{left}+{top}")
    root.attributes("-topmost", True)
    root.attributes("-transparentcolor", "black")
    root.update()

    # Make window click-through
    hwnd = win32gui.GetParent(root.winfo_id())
    styles = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
    win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE, styles | win32con.WS_EX_LAYERED | win32con.WS_EX_TRANSPARENT)

    canvas = tk.Canvas(root, width=width, height=height, bg="black", highlightthickness=0)
    canvas.pack()

    def update_overlay():
        canvas.delete("all")
        # Draw FOV Circle
        canvas.create_oval(center_x - fov_radius, center_y - fov_radius, 
                            center_x + fov_radius, center_y + fov_radius, 
                            outline="yellow", width=2)
        
        # Draw Detections
        capture_left = center_x - capture_width // 2
        capture_top = center_y - capture_height // 2
        
        if latest_results and len(latest_results) > 0 and latest_results[0].boxes is not None:
            for box in latest_results[0].boxes:
                coords = box.xyxy[0].cpu().numpy() # Ensure CPU numpy
                x1, y1, x2, y2 = map(float, coords)
                
                # Offset coordinates relative to screen
                x1 += capture_left
                x2 += capture_left
                y1 += capture_top
                y2 += capture_top
                
                canvas.create_rectangle(x1, y1, x2, y2, outline="lime", width=2)
        
        root.after(50, update_overlay)

    root.after(50, update_overlay)
    return root

def get_best_target(results):
    """Calculates the best target within FOV."""
    if not results or len(results) == 0 or results[0].boxes is None:
        return None
    
    capture_left = center_x - capture_width // 2
    capture_top = center_y - capture_height // 2
    
    best_box = None
    best_dist = float("inf")
    
    for box in results[0].boxes:
        coords = box.xyxy[0].cpu().numpy()
        x1, y1, x2, y2 = map(float, coords)
        
        # Adjust to global screen coordinates
        x1 += capture_left
        x2 += capture_left
        y1 += capture_top
        y2 += capture_top
        
        # Target point (Center X, Top 10% of Y for head)
        target_x = (x1 + x2) / 2
        target_y = y1 + (y2 - y1) * 0.10
        
        dx = target_x - center_x
        dy = target_y - center_y
        dist = math.hypot(dx, dy)
        
        if dist < fov_radius and dist < best_dist:
            best_dist = dist
            best_box = (target_x, target_y, dx, dy, dist)
            
    return best_box

def detection_loop(model):
    """Main inference and mouse movement loop."""
    global latest_results, latest_target
    sensitivity, _ = files.game_setting()
    
    # Tuning parameters
    coef_x = 0.8
    coef_y = 0.65
    steps = 1
    step_delay = 0.004
    
    with mss.mss() as sct:
        while True:
            try:
                # Recalculate capture area in case window moved (optional optimization: move this outside if window is static)
                capture_left = center_x - capture_width // 2
                capture_top = center_y - capture_height // 2
                
                monitor = {
                    "top": top + capture_top, 
                    "left": left + capture_left, 
                    "width": capture_width, 
                    "height": capture_height
                }
                
                img = np.array(sct.grab(monitor))[:, :, :3]
                
                # Inference
                # Remove verbose=False if you want logs, ensure imgsz matches model expectations
                latest_results = model(img, imgsz=320, conf=0.5, max_det=10, verbose=False)
                
                target = get_best_target(latest_results)
                
                if target is not None:
                    _, _, dx, dy, dist = target
                    if dist <= fov_radius:
                        move_x = int((dx / sensitivity) * coef_x)
                        move_y = int((dy / sensitivity) * coef_y)
                        
                        for _ in range(steps):
                            win32api.mouse_event(win32con.MOUSEEVENTF_MOVE, move_x, move_y, 0, 0)
                            time.sleep(step_delay)
                            
            except Exception as e:
                print("Capture failed:", e)
                time.sleep(0.1)

# --- Execution ---
# --- Execution ---
if __name__ == "__main__":
    # Set DPI Awareness
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        ctypes.windll.user32.SetProcessDPIAware()

    try:
        get_cs2_screen()
        model = load_model()
        root = create_overlay()
        
        # Start Detection Thread
        t = threading.Thread(target=detection_loop, args=(model,), daemon=True)
        t.start()
        
        root.mainloop()
        
    except Exception as e:
        print(f"Fatal Error: {e}")