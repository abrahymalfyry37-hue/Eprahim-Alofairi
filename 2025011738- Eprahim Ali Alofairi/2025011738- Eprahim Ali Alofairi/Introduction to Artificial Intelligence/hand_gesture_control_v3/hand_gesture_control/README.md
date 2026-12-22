# Hand Gesture Recognition and Computer Control System — Version 2

An academic, modular desktop application for second-year IT students. It uses OpenCV and MediaPipe's 21 hand landmarks to recognize explainable geometric gestures and optionally control the mouse, screenshots, and Windows volume.

## Version 2 improvements

- Normalized landmark measurements using palm scale instead of relying only on raw image coordinates.
- Improved gesture classification with distance-based finger extension, pinch ratio, confidence scores, and reduced confusion between Index Finger, Two Fingers, Pinch, and Open Palm.
- Temporal `GestureStabilizer` to prevent rapid gesture switching.
- Smoothed cursor movement with configurable sensitivity, screen margins, and coordinate clamping.
- Pinch clicks require a transition from released to pressed and respect a configurable cooldown.
- Dedicated Dashboard, Gesture Guide, Settings, and Activity Log pages.
- Local validated JSON configuration saved as `config.json`.
- Configurable camera index, detection/tracking confidence, sensitivity, click cooldown, screenshot directory, and enabled gestures.
- Global emergency stop and explicit ACTIVE/DISABLED control status.
- Automated tests for classification, normalized pinch distance, stability, coordinate mapping, and configuration round-trip.

## Installation

Use Python 3.10–3.12. Windows is recommended for the complete feature set, especially PyCaw volume control.

```bash
python -m venv .venv
# Windows
.venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

If the webcam is unavailable, the GUI reports the error and the application does not enable computer control. On Linux/macOS, camera and recognition can work, but Windows volume control is unavailable and PyAutoGUI may require accessibility permissions.

## Usage

1. Start the application with `python main.py`.
2. Open **Settings** and adjust the camera, confidence, sensitivity, click cooldown, screenshot directory, and individual gestures. Click **Save Settings**.
3. Start the camera and verify the live preview while control is disabled.
4. Press **Enable Control** only after confirming the recognized gesture is stable.
5. Use **EMERGENCY STOP** or a Closed Fist to disable computer control immediately.

## Gesture actions

| Gesture | Action |
|---|---|
| Open Palm | Enable computer control |
| Closed Fist | Pause computer control |
| Index Finger | Move the cursor with the fingertip |
| Pinch | One mouse click after pinch transition and cooldown |
| Two Fingers | Save a screenshot in the configured directory |
| Thumb Up | Increase Windows master volume |
| Thumb Down | Decrease Windows master volume |

## Architecture

- `app/gui.py`: responsive CustomTkinter pages and camera preview.
- `vision/camera.py`: non-blocking camera worker.
- `vision/hand_detector.py`: MediaPipe adapter and landmark drawing.
- `vision/gesture_recognizer.py`: normalized geometric classifier, pinch metric, and temporal stabilizer.
- `control/mouse_controller.py`: screen mapping, smoothing, boundaries, and click gating.
- `control/volume_controller.py`: optional Windows PyCaw adapter.
- `core/config.py`: dataclass configuration with JSON load/save and validation.
- `core/gesture_manager.py`: safety policy, cooldowns, gesture activation, and actions.
- `tests/test_v2.py`: automated offline tests.

## Testing

Run the offline test suite from the project directory:

```bash
python -m unittest discover -s tests -v
python -m compileall -q .
```

The automated tests do not claim to test a physical webcam, MediaPipe tracking quality, real mouse movement, screenshots, or Windows audio. Those require the target machine's camera, display session, permissions, and optional dependencies.

## Known limitations

The classifier is intentionally transparent rather than a trained neural model. Lighting, occlusion, hand orientation, mirrored camera input, and unusual poses can still affect recognition. Only the first detected hand is used for actions even though MediaPipe can detect two hands. Real hardware verification remains necessary before an academic demonstration involving mouse, screenshot, or volume actions.

## Version 3 academic demonstration features

Version 3 adds an **Algorithm Visualization** page showing the live annotated preview, 21-landmark analysis, finger UP/DOWN states, palm-normalized thumb-index distance, orientation, gesture, and confidence. The Dashboard includes a rolling FPS, frame processing time, recognition time, detection indicator, and stability view.

**Gesture Testing Mode** deliberately bypasses `GestureManager`, so recognized gestures are counted without moving the cursor, clicking, changing volume, or saving screenshots. Select an expected gesture, start test mode, and record successes/failures. The summary is a test counter, not an accuracy claim.

For the mathematical details, see [`docs/algorithm_explanation.md`](docs/algorithm_explanation.md). The computer-vision pipeline is: webcam frame → MediaPipe 21 landmarks → normalized geometric features → gesture classification → temporal stabilization → optional computer action.

## Version 3 validation status

Offline simulated tests, Python compilation, and module imports are run in the development sandbox. No physical webcam test is claimed: camera availability, MediaPipe tracking under real lighting, display coordinates, PyAutoGUI actions, screenshots, and Windows audio still require validation on the target computer.
