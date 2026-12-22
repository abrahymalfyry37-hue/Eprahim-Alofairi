"""Non-blocking OpenCV camera worker."""
import threading
import time
from typing import Callable, Optional

class CameraWorker:
    def __init__(self, camera_index: int = 0, on_frame: Optional[Callable] = None, on_error: Optional[Callable] = None):
        self.camera_index, self.on_frame, self.on_error = camera_index, on_frame, on_error
        self._thread = None; self._stop = threading.Event(); self._capture = None

    @property
    def running(self): return self._thread is not None and self._thread.is_alive()

    def start(self):
        if self.running: return
        self._stop.clear(); self._thread = threading.Thread(target=self._run, daemon=True); self._thread.start()

    def stop(self):
        self._stop.set()
        if self._capture is not None: self._capture.release()
        if self._thread and self._thread is not threading.current_thread(): self._thread.join(timeout=1.5)
        self._thread = None

    def _run(self):
        try:
            import cv2
            self._capture = cv2.VideoCapture(self.camera_index)
            self._capture.set(cv2.CAP_PROP_FRAME_WIDTH, 960); self._capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 540)
            if not self._capture.isOpened(): raise RuntimeError(f"Cannot open camera {self.camera_index}")
            while not self._stop.is_set():
                ok, frame = self._capture.read()
                if not ok: time.sleep(0.05); continue
                if self.on_frame: self.on_frame(frame)
        except Exception as exc:
            if self.on_error: self.on_error(str(exc))
        finally:
            if self._capture is not None: self._capture.release()
            self._capture = None
