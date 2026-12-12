# HandControl ✋🖱️

Control your computer with hand gestures, like a touchscreen in the air.

HandControl uses your webcam to track your hand in real time and turns simple gestures into mouse actions. No special hardware, just a laptop camera.

## Gestures

| Gesture | Action |
|---|---|
| Point with your index finger | Move the cursor |
| Quick pinch (thumb + index) and release | Click |
| Pinch and move your hand up/down | Scroll, like dragging on a touchscreen |
| Press `q` in the camera window | Quit |

A **pink dot** on your fingertip means you're hovering; a **green dot** means you're "touching."

## How it works

1. **Hand tracking:** [MediaPipe Hands](https://developers.google.com/mediapipe) finds 21 landmarks on your hand in every camera frame (OpenCV handles the camera).
2. **Cursor control:** the index fingertip is mapped from a "control box" in the middle of the camera view to the full screen, so you don't need to reach the edges of the frame.
3. **Pinch detection:** the distance between thumb tip and index tip is divided by the hand's size (wrist to middle-finger knuckle), so a pinch counts the same whether your hand is close to or far from the camera.
4. **Tap vs. scroll:** while pinched, the app watches the middle-finger knuckle (it stays still when you pinch, unlike your fingertips). If the hand barely moves, releasing the pinch is a **click**; if it moves past a threshold, it becomes a **scroll**.
5. **pyautogui** sends the actual mouse moves, clicks and scrolls to the operating system.

## Design decisions

- **Hysteresis:** a pinch starts below `0.30` and only ends above `0.40`. Using two thresholds stops the touch state from flickering when your fingers hover near the boundary.
- **Smoothing:** the cursor moves part of the way toward the target each frame (exponential smoothing), which removes camera jitter.
- **Tracking the knuckle, not the fingertip:** fingertips move when you pinch, which used to cancel clicks. The knuckle stays steady.
- **No scrolling on the return stroke:** scrolling only happens while fully pinched, so relaxing your fingers to reset doesn't scroll the page back.
- **Scroll leftovers:** small hand movements are accumulated until they add up to a whole scroll step, so slow scrolling still feels smooth.

## Run it

Requires **Python 3.12** (MediaPipe doesn't support 3.13 yet) and a webcam.

```bash
git clone https://github.com/ananditashenoy/HandControl.git
cd HandControl
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python main.py
```

**macOS:** allow **Camera** and **Accessibility** access for your terminal or VS Code in System Settings → Privacy & Security, then restart it.

## Tuning

All settings are at the top of `main.py`:

| Setting | What it does |
|---|---|
| `MARGIN` | Size of the control box (bigger = less hand movement needed) |
| `SMOOTHING` | Lower = smoother but slower cursor |
| `PINCH_ON` / `PINCH_OFF` | How close your fingers must be to start / stop touching |
| `MOVE_THRESHOLD` | How far your hand must move before a pinch becomes a scroll |
| `SCROLL_SPEED` | Scroll speed |

## Roadmap

- [x] Hand tracking and cursor control
- [x] Pinch to click
- [x] Pinch and drag to scroll
- [ ] Flick to scroll with momentum
- [ ] Fist gesture to pause tracking
- [ ] **Look + Pinch:** eye-gaze to aim the cursor, pinch to click

## Built with

Python · OpenCV · MediaPipe · pyautogui

---
Built by [Anandita Shenoy](https://github.com/ananditashenoy), CS @ University of Illinois Urbana-Champaign.
