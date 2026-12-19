# Backlog: Hand Gesture Mouse Controller

Control the mouse with hand gestures through a webcam. Python, OpenCV, MediaPipe. Targets: macOS and Windows.

Items are ordered by value and risk. Work top to bottom. Each item has a "done when" so it is clear when to stop. Rough numbers are fine at first; tuning comes later.

## Gesture Set

| Gesture | Action |
| --- | --- |
| Index finger extended | Cursor moves |
| Open palm (fingers fully splayed) | Cursor freezes, clicks armed |
| From open palm, index finger flexes | Left click |
| Two quick index flexes | Double click |
| Index and middle fingertips together (arms), then both curl | Right click |
| Pinch (thumb and index) | Drag (button held while pinched) |

Anything not recognized: cursor stays frozen, no clicks.

## Done

- [x] GitHub repo (public), `.gitignore`, `.gitattributes`
- [x] Branching: `main` plus short-lived feature branches, merged by pull request
- [x] Mac environment: Python 3.15.0, `.venv`, pinned `requirements.txt` (`mediapipe==1.4.0`, `opencv-contrib-python==5.1.0.95`)
- [x] Mac camera permission granted and verified

## Backlog

- [ ] **1. Hand on screen.** Webcam feed, mirrored, with hand landmarks drawn and a key to quit. *Done when:* your hand is tracked live. Includes finding out how MediaPipe 1.4.0's hand-tracking interface works.
- [ ] **2. Pose labels.** Show "POINTING" or "OPEN PALM" as text on the video, no mouse control yet. *Done when:* the label follows your hand reliably enough to trust.
- [ ] **3. Spike: can a finger flex be seen in the numbers?** Print a live measure of how bent the index finger is and watch it while tapping. *Done when:* you have decided whether a tap is detectable from the front. This is the riskiest assumption in the design.
- [ ] **4. Cursor control.** Pointing moves the cursor, open palm freezes it, a key quits. Includes installing the mouse library and granting Accessibility on the Mac. *Done when:* you can steer to a target and stop on it.
- [ ] **5. Left click and double click.** Index flex from the open palm. *Done when:* you can open a file by double-tapping.
- [ ] **6. Right click.** Index and middle together arms it, both curling fires it. *Done when:* a context menu opens reliably.
- [ ] **7. Pinch to drag.** *Done when:* you can move a file or select text.
- [ ] **8. Windows run.** Clone, create the environment, install from `requirements.txt`, run the earlier items. *Done when:* the same code works on both machines. Can be done whenever at the Windows machine.
- [ ] **9. Polish.** Smoothing, thresholds pulled into named constants, a demo GIF, README with setup steps for both systems.

## Icebox (only if needed)

- Calibration step (per-user finger range)
- One Euro filter for cursor smoothing
- Multi-monitor handling
- Fuller kill switch
- License
- Tests using fake landmark data

## Working Notes

- Start with one main file; split it when it begins doing two jobs.
- One branch and pull request per backlog item (or small group), merged once its "done when" is met.
- Put thresholds in named constants near the top of the file so tuning later is a quick edit.
- Keep a quit key from the first version that controls the mouse.
- Track a stable point (index knuckle or palm center) for cursor position instead of the fingertip, so flexing does not move the cursor.
- Do not install `opencv-python` alongside `opencv-contrib-python`.
