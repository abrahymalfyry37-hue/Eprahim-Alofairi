"""MediaPipe hand landmark detection, isolated behind a small adapter."""
from dataclasses import dataclass
from typing import List, Optional

@dataclass
class DetectedHand:
    landmarks: List[object]
    handedness: str = "Unknown"

class HandDetector:
    def __init__(self, max_hands=2, detection_confidence=0.65, tracking_confidence=0.65):
        try:
            import mediapipe as mp
        except ImportError as exc:
            raise RuntimeError("MediaPipe is not installed. Run: pip install -r requirements.txt") from exc
        self.mp = mp
        self.hands = mp.solutions.hands.Hands(static_image_mode=False, max_num_hands=max_hands,
            min_detection_confidence=detection_confidence, min_tracking_confidence=tracking_confidence)
        self.drawer = mp.solutions.drawing_utils
        self.connections = mp.solutions.hands.HAND_CONNECTIONS

    def process(self, frame) -> List[DetectedHand]:
        import cv2
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = self.hands.process(rgb)
        hands = []
        if result.multi_hand_landmarks:
            for i, hand in enumerate(result.multi_hand_landmarks):
                label = "Unknown"
                if result.multi_handedness and i < len(result.multi_handedness): label = result.multi_handedness[i].classification[0].label
                hands.append(DetectedHand(hand.landmark, label))
        return hands

    def draw(self, frame, hand: DetectedHand):
        self.drawer.draw_landmarks(frame, type("LandmarkList", (), {"landmark": hand.landmarks})(), self.connections)

    def close(self): self.hands.close()
