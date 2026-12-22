import tempfile, unittest
from pathlib import Path
from types import SimpleNamespace
from core.config import AppConfig
from vision.gesture_recognizer import classify, pinch_distance, GestureStabilizer
from control.mouse_controller import MouseController

def p(x,y): return SimpleNamespace(x=x,y=y)
def hand(kind="open"):
    lm=[p(.5,.78) for _ in range(21)]
    # palm and MCP/PIP row
    for i,x,y in [(1,.45,.68),(2,.38,.62),(3,.32,.56),(4,.25,.45),(5,.40,.62),(9,.50,.58),(13,.60,.62),(17,.70,.66)]: lm[i]=p(x,y)
    fingers={"index":(6,7,8,.40),"middle":(10,11,12,.52),"ring":(14,15,16,.64),"pinky":(18,19,20,.74)}
    for name,(pip,dip,tip,x) in fingers.items():
        if kind in ("open","two","index") and (kind=="open" or name in ("index","middle")) and not (kind=="index" and name=="middle"):
            lm[pip]=p(x,.45); lm[dip]=p(x,.28); lm[tip]=p(x,.10)
        else:
            lm[pip]=p(x,.68); lm[dip]=p(x,.70); lm[tip]=p(x,.72)
    if kind=="closed": lm[2]=p(.38,.62); lm[3]=p(.32,.64); lm[4]=p(.28,.66)
    elif kind=="pinch": lm[4]=p(.39,.43); lm[8]=p(.40,.44)
    elif kind=="thumbup": lm[2]=p(.38,.62); lm[3]=p(.32,.50); lm[4]=p(.28,.30)
    elif kind=="thumbdown": lm[2]=p(.38,.52); lm[3]=p(.32,.68); lm[4]=p(.28,.82)
    return lm

class TestRecognition(unittest.TestCase):
    def test_gestures(self):
        self.assertEqual(classify(hand("open"))[0], "Open Palm")
        self.assertEqual(classify(hand("two"))[0], "Two Fingers")
        self.assertEqual(classify(hand("index"))[0], "Index Finger")
        self.assertEqual(classify(hand("pinch"))[0], "Pinch")
        self.assertEqual(classify(hand("closed"))[0], "Closed Fist")
    def test_pinch_normalization(self): self.assertLess(pinch_distance(hand("pinch")), .42)
    def test_stability(self):
        s=GestureStabilizer(5,3)
        self.assertEqual(s.update("Index Finger",.9).gesture,"None")
        s.update("Index Finger",.9); self.assertEqual(s.update("Index Finger",.9).gesture,"Index Finger")
        self.assertEqual(s.update("Unknown",.2).gesture,"Index Finger")

class TestControls(unittest.TestCase):
    def test_mapping_boundaries(self):
        m=MouseController(sensitivity=1,margin=5)
        x,y=m.map_coordinates(0,0); self.assertGreaterEqual(x,0); self.assertGreaterEqual(y,0)
        x,y=m.map_coordinates(1,1); self.assertLessEqual(x,m.width); self.assertLessEqual(y,m.height)
    def test_config_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"config.json"; c=AppConfig(camera_index=2,screenshot_directory="shots"); c.save(path); loaded=AppConfig.load(path)
            self.assertEqual(loaded.camera_index,2); self.assertEqual(loaded.screenshot_directory,"shots")

if __name__ == "__main__": unittest.main()

class TestVersion3Features(unittest.TestCase):
    def test_landmark_analysis(self):
        from vision.gesture_recognizer import analyze_landmarks, hand_orientation
        info=analyze_landmarks(hand("pinch"))
        self.assertEqual(set(info["finger_states"]), {"index","middle","ring","pinky"})
        self.assertGreaterEqual(info["normalized_pinch_distance"], 0)
        self.assertIsInstance(hand_orientation(hand("open")), float)
    def test_performance_snapshot(self):
        from core.performance import PerformanceMonitor
        monitor=PerformanceMonitor(window=3)
        for _ in range(4): result=monitor.record(4.0,1.0,.8,.7)
        self.assertGreaterEqual(result["fps"],0); self.assertEqual(result["frame_processing_ms"],4.0); self.assertEqual(result["gesture_recognition_ms"],1.0)
    def test_testing_mode_never_executes_without_active(self):
        from core.testing import GestureTestSession
        session=GestureTestSession(); self.assertFalse(session.observe("Open Palm")); session.active=True; session.set_expected("Pinch"); self.assertFalse(session.observe("Open Palm")); self.assertTrue(session.observe("Pinch")); self.assertEqual(session.summary()["total"],2)
