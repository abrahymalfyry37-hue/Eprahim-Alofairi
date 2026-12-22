"""Persistent, validated application configuration for Version 2."""
from dataclasses import asdict, dataclass, field
import json
from pathlib import Path
from typing import Dict, Any

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.json"

@dataclass
class AppConfig:
    camera_index: int = 0
    detection_confidence: float = 0.65
    tracking_confidence: float = 0.65
    max_hands: int = 2
    mouse_sensitivity: float = 1.0
    smoothing: float = 0.35
    click_cooldown_seconds: float = 0.8
    pinch_threshold: float = 0.42
    screenshot_directory: str = "screenshots"
    screen_margin: int = 2
    enabled_gestures: Dict[str, bool] = field(default_factory=lambda: {
        "Open Palm": True, "Closed Fist": True, "Thumb Up": True,
        "Thumb Down": True, "Index Finger": True, "Two Fingers": True,
        "Pinch": True,
    })

    def validate(self):
        self.camera_index = max(0, int(self.camera_index))
        self.detection_confidence = min(1.0, max(0.1, float(self.detection_confidence)))
        self.tracking_confidence = min(1.0, max(0.1, float(self.tracking_confidence)))
        self.mouse_sensitivity = min(3.0, max(0.1, float(self.mouse_sensitivity)))
        self.smoothing = min(1.0, max(0.05, float(self.smoothing)))
        self.click_cooldown_seconds = max(0.2, float(self.click_cooldown_seconds))
        self.pinch_threshold = min(0.8, max(0.15, float(self.pinch_threshold)))
        self.screen_margin = max(0, min(20, int(self.screen_margin)))
        return self

    def save(self, path: Path = DEFAULT_CONFIG_PATH):
        self.validate(); path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(asdict(self), indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: Path = DEFAULT_CONFIG_PATH):
        path = Path(path)
        if not path.exists(): return cls()
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            known = {k: v for k, v in data.items() if k in cls.__dataclass_fields__}
            return cls(**known).validate()
        except (OSError, ValueError, TypeError, json.JSONDecodeError):
            return cls()
