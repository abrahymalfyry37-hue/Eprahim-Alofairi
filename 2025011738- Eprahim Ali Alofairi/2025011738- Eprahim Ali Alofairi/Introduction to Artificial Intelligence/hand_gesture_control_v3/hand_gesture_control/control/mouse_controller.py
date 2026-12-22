"""Safe mouse control with normalized mapping, smoothing and click gating."""
import time
class MouseController:
    def __init__(self, sensitivity=1.0, smoothing=0.35, margin=2, click_cooldown=0.8, pinch_release_frames=2):
        self.enabled = False; self.sensitivity = float(sensitivity); self.smoothing = float(smoothing)
        self.margin = int(margin); self.click_cooldown = float(click_cooldown)
        self._last = None; self._last_click = 0.0; self._pinch_frames = 0; self._released = True
        try:
            import pyautogui
            self.pyautogui = pyautogui; self.width, self.height = pyautogui.size(); pyautogui.PAUSE = 0.01
        except Exception:
            self.pyautogui = None; self.width = self.height = 1
    def set_enabled(self, value):
        self.enabled = bool(value)
        if not self.enabled: self._last = None; self._pinch_frames = 0; self._released = True
    def map_coordinates(self, x, y):
        """Map normalized camera coordinates into a safe screen rectangle."""
        lo, hi = self.margin / 100.0, 1.0 - self.margin / 100.0
        x = min(hi, max(lo, 0.5 + (x - 0.5) * self.sensitivity))
        y = min(hi, max(lo, 0.5 + (y - 0.5) * self.sensitivity))
        return (x - lo) / max(hi - lo, 1e-6) * self.width, (y - lo) / max(hi - lo, 1e-6) * self.height
    def move(self, x, y):
        if not self.enabled or not self.pyautogui: return False
        target = self.map_coordinates(x, y)
        if self._last is None: self._last = target
        alpha = min(1.0, max(0.05, self.smoothing))
        self._last = (self._last[0] + (target[0] - self._last[0]) * alpha,
                      self._last[1] + (target[1] - self._last[1]) * alpha)
        self.pyautogui.moveTo(*self._last, duration=0); return True
    def click(self, pinch_active=True):
        """Click only on a pinch transition, after a release, and after cooldown."""
        if not pinch_active:
            self._pinch_frames = 0; self._released = True; return False
        self._pinch_frames += 1
        if not self._released or self._pinch_frames < 2: return False
        now = time.monotonic()
        if self.enabled and self.pyautogui and now - self._last_click >= self.click_cooldown:
            self.pyautogui.click(); self._last_click = now; self._released = False; return True
        return False
