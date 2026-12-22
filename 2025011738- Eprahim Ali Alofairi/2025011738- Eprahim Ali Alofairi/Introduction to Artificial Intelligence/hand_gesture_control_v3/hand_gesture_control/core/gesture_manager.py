"""Maps stable gestures to debounced, configurable computer actions."""
import time
from pathlib import Path
class GestureManager:
    def __init__(self, mouse, volume, config, on_action=None):
        self.mouse, self.volume, self.config, self.on_action = mouse, volume, config, on_action
        self.control_enabled = False; self._last_action = {}
    def set_control(self, enabled):
        self.control_enabled = bool(enabled); self.mouse.set_enabled(self.control_enabled)
    def handle(self, gesture, landmarks=None):
        if gesture == "Unknown" or not self.config.enabled_gestures.get(gesture, True): return None
        now = time.monotonic(); cooldown = self.config.click_cooldown_seconds; action = None
        if gesture == "Open Palm": self.set_control(True); action = "Mouse control enabled"
        elif gesture == "Closed Fist": self.set_control(False); action = "Mouse control paused"
        elif not self.control_enabled: return None
        elif gesture == "Index Finger" and landmarks: self.mouse.move(landmarks[8].x, landmarks[8].y); action = "Moving cursor"
        elif gesture == "Pinch": action = "Mouse click" if self.mouse.click(True) else None
        elif gesture != "Pinch": self.mouse.click(False)
        if gesture == "Two Fingers" and now - self._last_action.get(gesture, 0) >= cooldown:
            try:
                import pyautogui
                folder = Path(self.config.screenshot_directory); folder.mkdir(parents=True, exist_ok=True)
                pyautogui.screenshot().save(folder / f"screenshot_{int(time.time())}.png"); action = "Screenshot captured"
            except Exception: action = "Screenshot unavailable"
        elif gesture == "Thumb Up" and now - self._last_action.get(gesture, 0) >= cooldown:
            action = "Volume increased" if self.volume.change(0.05) else "Volume unavailable"
        elif gesture == "Thumb Down" and now - self._last_action.get(gesture, 0) >= cooldown:
            action = "Volume decreased" if self.volume.change(-0.05) else "Volume unavailable"
        if action:
            self._last_action[gesture] = now
            if self.on_action: self.on_action(action)
        return action
