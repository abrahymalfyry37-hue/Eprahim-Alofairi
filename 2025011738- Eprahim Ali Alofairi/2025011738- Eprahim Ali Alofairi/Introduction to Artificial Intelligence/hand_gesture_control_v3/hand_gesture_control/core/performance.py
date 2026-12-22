"""Low-overhead rolling performance metrics for the camera pipeline."""
from collections import deque
import time
class PerformanceMonitor:
    def __init__(self,window=30): self.window=window; self._frames=deque(maxlen=window); self._processing=deque(maxlen=window); self._recognition=deque(maxlen=window); self.last=None
    def record(self,processing_ms,recognition_ms,detection_confidence=0.0,stability=0.0):
        now=time.perf_counter(); self._frames.append(now); self._processing.append(processing_ms); self._recognition.append(recognition_ms)
        fps=(len(self._frames)-1)/(self._frames[-1]-self._frames[0]) if len(self._frames)>1 else 0.0
        self.last={"fps":fps,"frame_processing_ms":sum(self._processing)/len(self._processing),"gesture_recognition_ms":sum(self._recognition)/len(self._recognition),"detection_confidence":detection_confidence,"gesture_stability":stability}
        return self.last
    def snapshot(self): return self.last or {"fps":0.0,"frame_processing_ms":0.0,"gesture_recognition_ms":0.0,"detection_confidence":0.0,"gesture_stability":0.0}
