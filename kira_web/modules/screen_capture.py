import numpy as np
import cv2
import pygetwindow as gw
from threading import Thread
import time
from PIL import ImageGrab

class ScreenCapture:
    def __init__(self):
        self.is_running = False
        self.current_frame = None
        self.target_window = None
        self.monitor = {"top": 40, "left": 0, "width": 800, "height": 640}
        
    def get_windows(self):
        """Lista janelas disponíveis"""
        windows = []
        for window in gw.getAllWindows():
            if window.title and window.visible:
                windows.append({
                    "title": window.title,
                    "rect": (window.left, window.top, window.width, window.height)
                })
        return windows
    
    def set_target_window(self, window_title):
        """Define janela alvo para captura"""
        try:
            window = gw.getWindowsWithTitle(window_title)[0]
            self.monitor = {
                "top": window.top,
                "left": window.left,
                "width": window.width,
                "height": window.height
            }
            self.target_window = window_title
            return True
        except:
            return False
    
    def start(self):
        """Inicia captura contínua"""
        self.is_running = True
        Thread(target=self._capture_loop, daemon=True).start()
    
    def stop(self):
        """Para captura"""
        self.is_running = False
    
    def _capture_loop(self):
        """Loop principal de captura"""
        while self.is_running:
            try:
                # Captura com PIL ImageGrab
                bbox = (
                    self.monitor["left"],
                    self.monitor["top"],
                    self.monitor["left"] + self.monitor["width"],
                    self.monitor["top"] + self.monitor["height"]
                )
                
                screenshot = ImageGrab.grab(bbox)
                frame = np.array(screenshot)
                
                # Converter RGB se necessário
                if len(frame.shape) == 3 and frame.shape[2] == 3:
                    self.current_frame = frame
                
                time.sleep(1/15)  # 15 FPS
                
            except Exception as e:
                print(f"Erro captura: {e}")
                time.sleep(0.5)
    
    def get_frame(self):
        """Retorna frame atual"""
        return self.current_frame
    
    def capture_region(self, x, y, width, height):
        """Captura região específica"""
        try:
            bbox = (
                self.monitor["left"] + x,
                self.monitor["top"] + y,
                self.monitor["left"] + x + width,
                self.monitor["top"] + y + height
            )
            
            screenshot = ImageGrab.grab(bbox)
            return np.array(screenshot)
        except:
            return None
    
    def get_simulator_windows(self):
        """Detecta janelas de simuladores conhecidos"""
        simulators = [
            "VE GSIM",
            "Tower Crane Simulator",
            "DJI Assistant",
            "Mission Planner",
            "QGroundControl"
        ]
        
        found_windows = []
        for window in gw.getAllWindows():
            for sim in simulators:
                if sim.lower() in window.title.lower():
                    found_windows.append({
                        "simulator": sim,
                        "title": window.title,
                        "rect": (window.left, window.top, window.width, window.height)
                    })
        
        return found_windows