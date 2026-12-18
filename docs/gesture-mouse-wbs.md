# Work Breakdown Structure: Hand Gesture Mouse Control

Control the computer mouse with hand gestures via webcam. Python, OpenCV, MediaPipe, PyAutoGUI/pynput. Version control on GitHub. Targets: macOS and Windows.

## Gesture Set

- Single pointed finger: moves the cursor
- Quick flick/flex of the finger: tap (click)
- Two quick taps: double tap (double click)
- Clenched fist: click and drag
- Two fingers: right mouse button, same gestures as a single finger

---

## 1. Project Setup

- [ ] 1.1 Create the GitHub repo (README, .gitignore for Python, .gitattributes)
- [ ] 1.2 Decide branching approach (main plus short-lived feature branches)
- [ ] 1.3 Set up the Python environment and `requirements.txt` on the Mac
- [ ] 1.4 Clone and set up the same environment on Windows
- [ ] 1.5 Grant OS permissions (camera, Accessibility) on both machines
- [ ] 1.6 Define project structure (modules for capture, tracking, gestures, mouse control, config)

## 2. Camera and Hand Tracking

- [ ] 2.1 Capture webcam frames with OpenCV and mirror the image
- [ ] 2.2 Run MediaPipe hand landmark detection
- [ ] 2.3 Draw landmarks on screen for debugging
- [ ] 2.4 Handle no-hand-detected and multi-hand cases
- [ ] 2.5 Measure and record baseline FPS and latency

## 3. Finger State Detection

- [ ] 3.1 Determine per-finger extended/curled state
- [ ] 3.2 Count extended fingers (one, two, fist, open hand)
- [ ] 3.3 Make detection rotation- and distance-tolerant
- [ ] 3.4 Add frame-stability requirement before a pose counts

## 4. Cursor Control

- [ ] 4.1 Choose the tracking reference point (knuckle vs. fingertip)
- [ ] 4.2 Define the active box and map it to screen coordinates
- [ ] 4.3 Implement smoothing (moving average, then One Euro filter)
- [ ] 4.4 Move the real cursor through the mouse wrapper
- [ ] 4.5 Handle screen scaling and multiple monitors
- [ ] 4.6 Add the kill switch and failsafe

## 5. Tap and Click Detection

- [ ] 5.1 Compute the finger joint angle over time
- [ ] 5.2 Detect a flex-and-return with hysteresis thresholds
- [ ] 5.3 Freeze the cursor during a flex
- [ ] 5.4 Send left click
- [ ] 5.5 Implement double-tap timing window

## 6. Fist Click-and-Drag

- [ ] 6.1 Build the drag state machine (idle, pressed, dragging, released)
- [ ] 6.2 Pick a stable reference point for the fist
- [ ] 6.3 Prevent a cursor jump on pointing-to-fist transitions
- [ ] 6.4 Release the button on tracking loss or timeout

## 7. Two-Finger Right Click

- [ ] 7.1 Detect the two-finger mode
- [ ] 7.2 Reuse tap, double-tap, and drag logic with right-button events
- [ ] 7.3 Handle in-between poses when switching between one and two fingers

## 8. Configuration and Tuning

- [ ] 8.1 Move thresholds, timings, and smoothing values into a config file
- [ ] 8.2 Build a simple debug overlay or tuning view
- [ ] 8.3 Tune for different lighting and hand sizes

## 9. Cross-Platform Testing

- [ ] 9.1 Test the full gesture set on the Mac
- [ ] 9.2 Test the full gesture set on Windows
- [ ] 9.3 Fix OS-specific issues (scaling, camera index, permissions)
- [ ] 9.4 Test edge cases (dropouts, fast movement, poor lighting)

## 10. Documentation and Wrap-Up

- [ ] 10.1 Write README with setup steps for both OSes
- [ ] 10.2 Document the gesture guide
- [ ] 10.3 Tag a first release on GitHub

---

## Cross-Platform Notes

- **macOS permissions:** grant the terminal or IDE Camera and Accessibility access (System Settings > Privacy & Security). Global hotkeys may also need Input Monitoring.
- **Screen scaling:** Retina (Mac) and DPI scaling (Windows) can make screen pixels differ from reported size. Use the reported screen size and test on both.
- **Camera backends:** AVFoundation on Mac, DirectShow/Media Foundation on Windows. Camera index, resolution, and frame rate defaults can differ.
- **Package versions:** MediaPipe is picky about Python versions, and Apple Silicon needs an arm64-compatible build. Use a virtual environment and pinned `requirements.txt` on both machines.
- **Git:** use `.gitattributes` to avoid line-ending noise between Mac and Windows.
- **Code structure:** keep OS-specific pieces (permission checks, mouse backend, hotkeys) behind a small wrapper.

## Suggested Milestones

Phases 2 through 7 follow the suggested build order and each makes a natural GitHub milestone.
