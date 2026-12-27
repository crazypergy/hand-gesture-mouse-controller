# Lessons Learned 2: Hand Tracking, Gesture Labels, and Tap Detection

Covers Sprint 1 work after environment setup (see `LESSONS-LEARNED-1.md`): live hand tracking with MediaPipe, classifying hand poses, and measuring whether a finger tap is detectable from a webcam.

**Versions used:** Python 3.15.0, MediaPipe 1.4.0, `opencv-contrib-python` 5.1.0.95, macOS.

---

## 1. MediaPipe 1.4.0: Use the Tasks Interface

- **`mp.solutions` does not exist in 1.4.0.** `mp.solutions.drawing_utils` and `mp.solutions.hands` raise `AttributeError: module 'mediapipe' has no attribute 'solutions'`. Most online tutorials use this older interface.
- Use the **Tasks** interface instead: `mp.tasks.vision.HandLandmarker`, configured with `HandLandmarkerOptions`.
- **A model file is required.** Download `hand_landmarker.task` from the Models section of MediaPipe's Hand Landmarker page and point `model_asset_path` at it. The path is relative to the folder the script runs from, so run from the project root.
- **Running modes:** image, video, and live stream. Video mode is synchronous (`detect_for_video` returns the result directly) and is the simplest for a first webcam loop. Live stream mode uses a callback and drops frames when busy.
- **Timestamps** are required in video mode. They must be integers in milliseconds that always increase. `int(time.monotonic() * 1000)` works; `time.time()` can jump if the system clock changes.
- **Frames must be wrapped.** `detect_for_video` takes an `mp.Image`, not a raw array, and expects RGB, while OpenCV delivers BGR:

```python
frame = cv2.flip(frame, 1)                       # mirror first
rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
result = landmarker.detect_for_video(mp_image, timestamp_ms)
```

- Flip **before** detection so the landmarks and the displayed frame share the same mirrored coordinates. Flip after the frame is read and the read is confirmed successful.
- **Results:** `result.hand_landmarks` is a list with one entry per detected hand. Each hand is a list of 21 landmarks with `.x`, `.y`, `.z`. `x` and `y` are normalized (0 to 1), so convert to pixels:

```python
height, width, _ = frame.shape        # calculate once per frame
x = int(landmark.x * width)
y = int(landmark.y * height)
cv2.circle(frame, (x, y), 4, (0, 255, 0), -1)
```

- Set `num_hands=1` if only one hand matters.
- **Landmark numbering:** 0 wrist; 1 to 4 thumb; 5 to 8 index (6 middle joint, 8 tip); 9 to 12 middle; 13 to 16 ring; 17 to 20 pinky. Labeling each dot with its number (`enumerate` plus `cv2.putText`) makes this clear in minutes.

---

## 2. Auto-Generated Code: Verify Before Trusting

Code from an editor's auto-generation produced several problems:

- It mixed the **old `mp.solutions` interface** with the new Tasks interface.
- It copied **documentation placeholders** (such as `decoded_video_frames`) that do not exist in a webcam program.
- Documentation for a **different task** (Gesture Recognizer) can look almost identical to the Hand Landmarker guide. Check the class names.
- It produced a classifier using a **fixed threshold** that mislabeled everything (see section 4).
- Editors can add **accidental auto-imports**, such as `from pdb import main` (Python's debugger), which silently shadows your own `main`.

Useful check for any generated function: ask where each number comes from and why.

---

## 3. Python Errors Worth Recognizing

| Symptom | Cause |
| --- | --- |
| `SyntaxError` on a `break` | `break` only works inside a loop. Wrap the program in `def main():` and use `return` for early exits. |
| "Expected expression" underlining the line **after** the real problem | An unclosed parenthesis or a half-written line above (for example `main (` instead of `def main():`). The error appears where Python gave up, not where the mistake is. |
| "Expected an indented block" | A line ending in `:` is followed by a line that is not indented one level deeper. Check mixed tabs and spaces. |
| Numbers in a function's parameter list | `def f(landmarks, 8, 6)` is invalid. Parameters are placeholder names; numbers are supplied at the call. |
| `extended = {` followed by a loop | Opened a dictionary instead of creating an empty one. Use `extended = {}`, then fill it in a loop. |
| `NameError` or "x is not defined" | The name was never assigned in scope. Common causes: forgetting the inner loop that creates the variable, or old code left at the top level of the file referring to names that only exist inside a function. |
| `'HandLandmarker' object has no attribute 'x'` | Confusable names: `landmarker` (the detector) vs `landmark` (one point). Distinct names, like `point`, avoid this. |
| `module 'cv2' has no attribute 'cirlce'` | Typo in a library function name. Use autocomplete (Ctrl+Space). |
| Missing a closing parenthesis | The error often points at a later line. |

Other lessons:

- Create variables inside the loop that needs them. A per-frame value (like `height, width`) belongs once per frame, not inside the per-landmark loop.
- `if __name__ == "__main__":` before `main()` prevents the camera from opening when the file is merely imported.
- Counters must be initialized **before** the loop. `frame_count = 0` inside the loop resets every frame.

---

## 4. Classifying Poses: Why a Fixed Threshold Fails

A generated classifier called a finger "extended" if its tip was more than 0.1 from the wrist. Result: the label said "Open Hand" for every pose.

- A curled fingertip is still far from the wrist.
- Distances in frame units grow when the hand is close to the camera and shrink when it is far, so any single cutoff is wrong at some distance.

**Better test, no threshold:** a finger is extended if its **tip is farther from the wrist than its own middle joint is.** Both distances scale together with camera distance, so the answer stays correct anywhere.

```python
FINGERS = {                      # (tip landmark, middle-joint landmark)
    "index":  (8, 6),
    "middle": (12, 10),
    "ring":   (16, 14),
    "pinky":  (20, 18),
}

def is_finger_extended(landmarks, tip_index, joint_index):
    wrist = landmarks[0]
    tip = landmarks[tip_index]
    joint = landmarks[joint_index]
    tip_distance = math.dist((tip.x, tip.y), (wrist.x, wrist.y))
    joint_distance = math.dist((joint.x, joint.y), (wrist.x, wrist.y))
    return tip_distance > joint_distance

def identify_gesture(hand_landmarks):
    extended = {}
    for name, (tip, joint) in FINGERS.items():
        extended[name] = is_finger_extended(hand_landmarks, tip, joint)

    others_curled = not (extended["middle"] or extended["ring"] or extended["pinky"])

    if extended["index"] and others_curled:
        return "Pointing"
    if all(extended.values()):
        return "Open Hand"
    if not any(extended.values()):
        return "Fist"
    return "Unknown Gesture"
```

- The thumb is skipped on purpose: it moves sideways, so tip-versus-joint distance is a poor test for it.
- Keep the label text on screen while developing (`cv2.putText(frame, gesture, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)`). `putText` positions the text's **bottom-left** corner and only accepts plain ASCII.
- Put gesture logic in functions outside `main()`. It then needs only landmark numbers, not the camera, and can later be tested with fake data.

---

## 5. Can a Finger Tap Be Detected? (Spike Results)

**Measure:** the ratio `tip_distance / joint_distance` for the index finger, relative to the wrist.

```python
def finger_ratio(landmarks, tip_index, joint_index):
    wrist = landmarks[0]
    tip = landmarks[tip_index]
    joint = landmarks[joint_index]
    tip_distance = math.dist((tip.x, tip.y), (wrist.x, wrist.y))
    joint_distance = math.dist((joint.x, joint.y), (wrist.x, wrist.y))
    return tip_distance / joint_distance
```

**Findings (palm facing the camera, other fingers splayed):**

- Straight finger: ratio about **1.30 to 1.35**. Curled: below 1.0, down to about 0.7.
- **Frame rate decides reliability.** At the camera's default 1080p, frames arrived about **66 ms** apart (about 15 fps) and each tap showed up as a **single-frame** dip, easy to miss. At **640x480**, frames arrived about **33 ms** apart (about 30 fps) and a tap lasted **3 to 5 frames**.
- Quick taps bottomed out around **0.95 to 1.07**; slower, full curls reached **0.67 to 0.8**.
- Hand tracking does not need 1080p. Request a smaller capture size with `cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)` and `cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)`, and check the resulting timestamps (the camera may not honor every request).
- Printing the ratio with its timestamp each frame (`print(f"{timestamp_ms} {ratio:.2f}")`) is the easiest way to see the real signal.
- A finger that is not fully straight rests lower (about 1.11 to 1.16), so a fixed trigger value is fragile.

**Planned click rule:**

- Fire when the ratio falls **0.15 or more below its maximum over the last ~10 frames**.
- Re-arm when it returns to within ~0.05 of that maximum.
- Require the other three fingers to be extended, and add a cooldown of about 250 ms after a click.

---

## 6. Git Lessons

- **`.gitignore` does not affect files git already tracks.** If a file was committed before the ignore rule existed, edits still show up as changes. To stop tracking it without deleting it from disk: `git rm --cached <file>`.
- **"Your local changes would be overwritten by checkout"** means a tracked file has uncommitted edits that differ on the target branch. Save a copy of the work somewhere safe, use `git restore <file>` to discard the edits to that file, then switch branches. Untracked files (like a brand-new `main.py`) come along when switching branches.
- Deleting a branch on GitHub does not move you off it locally. Switch to `main`, `git pull`, then delete the local branch.
- Keep throwaway files and backup copies out of the project root, or `git add .` will commit them. Add specific files by name instead.
- Decide deliberately whether to commit large binaries (such as the model file) and scratch work, and mark binaries in `.gitattributes`.

---

## 7. Design Observations for Later

- **Distance from the camera matters.** Too close and the hand leaves the frame and tracking stops; too far and gestures must be large. Sizing the cursor "active box" relative to the hand's apparent size may help.
- **Laptop vs. desktop.** A laptop camera always faces the user, so the hand must be raised in front of the screen. Camera placement (an external webcam or a phone aimed at the desk) is worth testing before considering eye tracking, which is coarser and cannot click.
- **Kill switch.** The hand leaving the frame hands control back to the physical mouse and cancels anything in progress, including releasing a held mouse button. Wait a few frames before disengaging so a single missed detection does not drop control.
- **Fist label.** Adding a Fist pose is easy; making it trigger scrolling safely needs a stability requirement so a loosely curled hand does not scroll by accident, and the pinch check must run before the fist check.

---

## 8. Process Lessons

- Work in phases that each answer a yes-or-no question, and keep a lean backlog.
- **Spike the riskiest assumption first.** A 15-minute measurement showed taps are detectable and exposed the frame-rate problem before any cursor code existed.
- Test one piece at a time and print or display intermediate values (landmark numbers, a ratio, a label) instead of guessing.
- Reading the error message literally usually points to the cause: which name is undefined, which attribute is missing, which line the syntax broke on (and one line earlier).
