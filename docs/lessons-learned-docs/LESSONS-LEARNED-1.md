# Lessons Learned: Setting Up a Webcam Hand-Gesture Project

Python, OpenCV, and MediaPipe on macOS (with a Windows machine as a second target), version-controlled on GitHub. This covers setup problems, clarifications, and reusable snippets.

**Versions used:** Python 3.15.0, MediaPipe 1.4.0, OpenCV (`opencv-contrib-python`) 5.1.0.95, VS Code, macOS.

---

## 1. Environment Setup

### 1.1 "I can't find my `.venv`" / `which python` says "not found"

- **Hidden folder:** folders starting with a dot are hidden in macOS Finder. Toggle with Cmd+Shift+. (period), or run `ls -a` in a terminal.
- **`python` does not exist on macOS outside a virtual environment.** Only `python3` does. Inside an activated environment, `python` works. So "not found" is expected when the environment is not active.
- Run these checks from the project folder, not the filesystem root.
- **Quick diagnosis:** with the environment active, `which python` should print a path ending in `.venv/bin/python`. `pip show <package>` prints a `Location:` line showing where a package was really installed, which settles whether anything went into the global Python by mistake.
- **VS Code** usually detects a `.venv` in the opened project folder and selects it automatically. If not, Command Palette (Cmd+Shift+P) then "Python: Select Interpreter". Open the project *folder*, not just a single file.

### 1.2 MediaPipe installs its own OpenCV

- Installing MediaPipe pulled in `opencv-contrib-python`, which is a superset of `opencv-python`.
- **Never install `opencv-python` alongside it.** Two OpenCV builds in one environment fight over the same `cv2` module and cause hard-to-diagnose errors.
- After installing MediaPipe, check `pip list` before adding any OpenCV package.

### 1.3 Two different OpenCV version numbers

- `cv2.__version__` printed `5.1.0`, but the pip package version was `5.1.0.95`.
- `requirements.txt` needs the **pip** version. Get it from `pip list` or `pip show`.

### 1.4 Check Python version support first

- MediaPipe supports only certain Python versions, and the newest Python release is often not on the list yet. Check the package's page on PyPI before choosing a Python.
- The Python that ships with macOS is old and meant for the system. Install a suitable one (python.org installer, Homebrew, or pyenv).

### 1.5 Write `requirements.txt` by hand, not with `pip freeze`

- `pip freeze` dumps every installed package, including OS-specific ones. A freeze from a Mac can contain packages that fail to install on Windows.
- Instead, list only the packages your code imports directly, each pinned with `==`:

```text
mediapipe==1.4.0
opencv-contrib-python==5.1.0.95
```

- List packages the code imports directly even when another package would install them as a dependency.
- Leave out libraries you do not need yet (for example, the mouse-control library) so the file stays an honest record.

### 1.6 macOS permissions belong to the app, not to Python

- Camera access (and later, Accessibility access for controlling the mouse) is granted to the **application that launched the code**: Terminal, iTerm, or VS Code. If you run from VS Code, VS Code needs the permission.
- Permissions live under System Settings, Privacy & Security.
- After changing a permission, quit and reopen the app.
- **Symptoms of a missing camera permission:** the camera fails to open, or frames come back empty or black, often with no clear error message.
- Continuity Camera can make a nearby iPhone appear as camera index 0.

### 1.7 Camera smoke test

A minimal script to confirm the camera works:

```python
import cv2

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Cannot open camera")
else:
    ok, frame = cap.read()
    if ok:
        print("Frame shape:", frame.shape)
    else:
        print("Camera opened but no frame was returned.")

cap.release()
```

- `cv2.VideoCapture(0)` opens camera index 0.
- `isOpened()` fails when permissions are missing or the camera is busy.
- `read()` returns `ok` (did it work?) and `frame` (the image as an array).
- `frame.shape` is (height, width, color channels). Result here was `(1080, 1920, 3)`: 1080 rows by 1920 columns, in blue/green/red order.
- If the result is all zeros, `frame.mean()` close to 0 indicates a black frame (usually a permission problem).
- 1080p is more data than hand tracking needs. Requesting 640x480 or 1280x720 reduces latency.

---

## 2. Git and GitHub

### 2.1 A new branch does not appear on GitHub

- `git switch -c` and `git commit` only change the **local** repository. GitHub learns about a branch when it is pushed.
- Check the remote: `git remote -v` should list `origin` with the GitHub URL.
- Check what GitHub already has: `git ls-remote --heads origin`.
- Push and link the branch: `git push -u origin <branch>`. The `-u` sets the upstream so later pushes and pulls need no arguments.
- A pull request compares against `main` on GitHub, so `main` must be pushed first.

### 2.2 Create the GitHub repo empty

When a local repo already has a README, `.gitignore`, and commits, create the GitHub repo **without** a README, `.gitignore`, or license. Initializing both ends causes a merge headache on the first push.

### 2.3 Cleanup after a squash merge

After merging a pull request, `git switch main`, `git pull`, then `git branch -d <branch>`. If the PR was squash-merged, Git may refuse `-d` because squashing creates a new commit and the original branch looks unmerged. Once the merge is confirmed on GitHub, `git branch -D <branch>` is safe.

### 2.4 Create `.gitattributes` and `.gitignore` before the first commit

Ignoring a file later does not remove it from history, and line endings are baked in as first committed.

### 2.5 `.gitignore` notes

- A trailing `/` matches **directories only**. A file such as `.DS_Store` must be listed without the slash.
- `venv/` and `.venv/` are different names, and Git treats them as separate patterns. Both are common, so listing both is reasonable. `env/` is a third common name.
- Git never warns about a pattern that matches nothing. To debug, run `git check-ignore -v <path>`, which shows which rule matches a file.
- Keep demo images or GIFs meant for the README out of broad patterns like `*.gif`.
- For a public repo, ignore folders where webcam captures or test recordings of yourself might land.

### 2.6 Line endings: LF vs CRLF

- **LF** (`\n`) is the line ending on macOS and Linux. **CRLF** (`\r\n`) is used on Windows. The names come from typewriters: carriage return (back to the left edge) plus line feed (advance the paper).
- Without rules, switching between a Mac and a Windows machine can show whole files as changed, and shell scripts with CRLF endings often fail on macOS and Linux.
- `.gitattributes` fixes this:

```properties
# Auto-detect text files and normalize line endings to LF on commit
* text=auto

# Enforce LF on checkout for scripts and code
*.sh text eol=lf
*.py text eol=lf
*.js text eol=lf

# Enforce CRLF on checkout for Windows-specific files
*.bat text eol=crlf
*.cmd text eol=crlf
*.ps1 text eol=crlf

# Never modify binary files
*.png binary
*.jpg binary
*.jpeg binary
*.gif binary
*.webp binary
*.ico binary
*.pdf binary
*.mp4 binary
*.mov binary
*.task binary
*.tflite binary
```

- `* text=auto` stores text files with LF inside the repo on every OS.
- `binary` stops Git from "fixing" line endings inside images, videos, and MediaPipe model files, which would corrupt them.
- `.gitattributes` only affects files as they are added or checked out. After changing rules later, `git add --renormalize .` re-applies them to tracked files.

### 2.7 Python `.gitignore` starting point

```ignore
# Python bytecode and caches
__pycache__/
*.pyc
*.pyo
.pytest_cache/
.mypy_cache/
.ruff_cache/

# Virtual environments
venv/
.venv/
env/

# Packaging and build output
build/
dist/
*.egg-info/

# Secrets, local config, logs
.env
config.local.*
*.log

# OS clutter
.DS_Store
Thumbs.db
Desktop.ini

# Editors
.vscode/
.idea/

# Project-specific (add as needed)
scratch/
captures/
recordings/
```

GitHub also publishes a standard Python template that is a good starting point.

### 2.8 Command reference

| Command | Purpose |
| --- | --- |
| `source .venv/bin/activate` | Activate the virtual environment (macOS/Linux) |
| `which python` | Confirm the active Python is inside `.venv` |
| `ls -a` | List files including hidden ones |
| `pip show <package>` | Show version and install location |
| `git remote -v` | Show the remote URL |
| `git ls-remote --heads origin` | List branches that exist on GitHub |
| `git push -u origin <branch>` | Push a branch and link it to the remote |
| `git check-ignore -v <path>` | Show which ignore rule matches a file |
| `git add --renormalize .` | Re-apply `.gitattributes` rules to tracked files |

### 2.9 Branching approaches (short version)

For a solo project, **main plus short-lived feature branches merged by pull request** (GitHub Flow) is the sweet spot: simple, keeps `main` working, and produces a readable history. Git Flow is mostly overhead without a team or scheduled releases. Squash merging gives one tidy commit per feature.

---

## 3. Gesture-Control Design Lessons

### 3.1 The pipeline

Capture frames (OpenCV, mirrored so left and right feel natural), find 21 hand landmarks (MediaPipe), classify the gesture from the geometry of those points, then send mouse events to the OS.

### 3.2 Landmark geometry

- A finger counts as extended if its tip is farther from the wrist than its middle joint is.
- Use distances and joint angles, not raw coordinates. They survive hand rotation and moving closer to the camera.
- Normalize distances by hand size (for example, wrist to middle knuckle) so thresholds do not depend on camera distance.

### 3.3 Cursor control

- Map a smaller "active box" in the camera frame to the whole screen. A hand cannot comfortably span the entire frame.
- Raw landmarks jitter. Smooth with a moving average at first. The One Euro filter smooths heavily when moving slowly and stays responsive when moving fast.
- **Track a stable point (index knuckle or palm center), not the fingertip.** Flexing a finger moves the fingertip, so the cursor slides off the target at the moment of a click.
- An "open palm freezes the cursor" state works like lifting a mouse off the pad: it lets you reposition your hand, and it means the cursor is already stationary when you click.
- Make anything unrecognized the safe default: cursor frozen, no clicks. Always keep a quit key.

### 3.4 Gesture detection

- **Hysteresis:** use different thresholds for entering and leaving a state so noise does not cause flicker.
- **Stability frames:** require a pose to hold for several frames before acting, so in-between poses during transitions do not trigger actions.
- **Quick taps are short.** A flick lasts roughly 100 to 150 ms, only 3 to 5 frames at 30 fps. Detect a partial flex (for example, 60 to 70 percent of the finger's range) rather than waiting for a full curl.
- **Arming stages remove ambiguity.** For a two-finger click, requiring the fingertips to come together first (arming) tells the program which click is intended before the flex starts, so there is no need for a latency-adding wait to see which fingers move.
- **Held gestures** (such as a pinch that holds the mouse button down) need a safe release: release the button if tracking is lost or a timeout passes.
- Keep a short history of recent cursor positions so the cursor can be snapped back if the hand's shape changes while it is being frozen.
- Show the current state (for example, MOVE, FROZEN, ARMED) as text on the camera view. Invisible states cause misfires.
- Absolute thresholds vary between people and days. A short calibration step (measure full splay and full curl, then express thresholds as percentages) is a good later improvement.

### 3.5 Process lessons

- Build in phases, each answering a yes-or-no question (does the camera see my hand? can I move the cursor? can I click?). Something always works, and risky assumptions are tested early.
- Test the riskiest assumption first with a small spike. Here, that is whether a finger flex is visible in the data from a front-facing webcam.
- Put thresholds in named constants near the top of the file so tuning later is a quick edit.

---

## 4. Risks Worth Checking Early

1. **Finger flex seen from the front.** When the palm faces the camera, a flex happens along the camera's line of sight, which is the weakest direction for a webcam. The finger looks shorter instead of visibly bending. Test this before building on it.
2. **MediaPipe interface changes.** Many tutorials use the older "solutions" hand-tracking interface, while newer releases use the "Tasks" interface. Read the documentation for the installed version instead of copying older code.
3. **Very new Python versions.** Packages may lag behind. Record the Python version in the README.
4. **Cross-platform differences (not yet verified):** macOS needs Camera and Accessibility permissions; Retina and Windows display scaling can make screen pixel counts differ from what the OS reports; OpenCV uses different camera backends per OS, so camera index and default resolution can differ.
5. **Fatigue.** Holding a fully splayed hand is more tiring than a relaxed pose.
