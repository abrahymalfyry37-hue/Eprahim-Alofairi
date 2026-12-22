# Algorithm Explanation — Version 3

## 1. Computer vision pipeline

```text
Webcam frame -> OpenCV BGR image -> MediaPipe Hands
             -> 21 normalized landmarks -> geometric features
             -> gesture classifier -> temporal stabilizer -> optional action
```

MediaPipe Hands supplies 21 landmarks for each detected hand. The important indices are: wrist `0`, thumb tip `4`, index tip `8`, middle tip `12`, ring tip `16`, and pinky tip `20`. PIP joints are `6, 10, 14, 18`; MCP joints are `5, 9, 13, 17`.

## 2. Distance normalization

Raw landmark distances change when the hand moves closer to the camera. Version 3 uses a palm scale:

`S = max(distance(wrist, middle_MCP), distance(index_MCP, pinky_MCP), epsilon)`

The thumb-index pinch feature is:

`D_normalized = distance(thumb_tip, index_tip) / S`

A small normalized value means the two fingertips are close relative to the palm. This makes the threshold more stable than a fixed pixel distance.

## 3. Finger state detection

For each non-thumb finger, the classifier compares the distance from the wrist to the fingertip with the distance from the wrist to the PIP joint:

`UP if distance(wrist, tip) > distance(wrist, PIP) + 0.20*S`

This radial rule is less dependent on the hand being perfectly vertical than the original y-coordinate-only rule. It is still a heuristic, not a trained model.

## 4. Gesture rules

- **Open Palm:** index, middle, ring, and pinky are UP.
- **Closed Fist:** all four non-thumb fingers are DOWN and the thumb is neutral.
- **Thumb Up/Down:** all four non-thumb fingers are DOWN and the thumb vector is sufficiently above/below its MCP.
- **Index Finger:** only index is UP.
- **Two Fingers:** index and middle are UP; ring and pinky are DOWN.
- **Pinch:** index is UP, middle is DOWN, and `D_normalized <= pinch_threshold`.

Pinch is evaluated before Index Finger to avoid confusing a pinched index pose with ordinary pointing.

## 5. Temporal stabilization

A rolling window stores recent `(gesture, confidence)` observations. The majority gesture must occur at least `min_samples` times before it replaces the displayed/action gesture. This prevents one noisy frame from immediately moving the cursor or triggering a click. The stabilizer reports both average confidence and the number of supporting samples.

## 6. Performance measurement

`PerformanceMonitor` uses `time.perf_counter()` and rolling deques. It records frame processing time, recognition time, and timestamps. FPS is estimated over the rolling frame window:

`FPS = (number_of_frames - 1) / (last_timestamp - first_timestamp)`

These measurements are diagnostic indicators, not accuracy measurements.

## 7. Testing methodology

The automated tests use deterministic synthetic landmark arrays. They verify mathematical behavior, classification branches, stabilizer voting, performance aggregation, configuration persistence, and safe coordinate mapping. They do **not** prove webcam accuracy. Real validation requires a camera, lighting variations, different hand orientations, and a human test protocol recording successes and failures.
