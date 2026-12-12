import math
import cv2
import mediapipe as mp
import pyautogui

pyautogui.PAUSE = 0
pyautogui.FAILSAFE = False

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

screen_w, screen_h = pyautogui.size()
camera = cv2.VideoCapture(0)

MARGIN = 0.2
SMOOTHING = 0.3
cursor_x, cursor_y = screen_w / 2, screen_h / 2

# --- Touch settings ---
PINCH_ON = 0.30        # closer than this = start touching
PINCH_OFF = 0.40       # farther than this = stop touching
MOVE_THRESHOLD = 0.04  # how far the KNUCKLE must move before it counts as scrolling
SCROLL_SPEED = 10      # bigger = faster scrolling

touching = False
scrolling = False
touch_start_y = 0
last_y = 0
scroll_leftover = 0.0
status = "hover"


def distance(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)


while True:
    success, frame = camera.read()
    if not success:
        break

    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    cv2.rectangle(frame,
                  (int(MARGIN * w), int(MARGIN * h)),
                  (int((1 - MARGIN) * w), int((1 - MARGIN) * h)),
                  (255, 200, 0), 2)

    if results.multi_hand_landmarks:
        hand = results.multi_hand_landmarks[0]
        mp_draw.draw_landmarks(frame, hand, mp_hands.HAND_CONNECTIONS)
        lm = hand.landmark
        tip, thumb = lm[8], lm[4]
        knuckle = lm[9]  # base of the middle finger: stays still when you pinch

        # --- Is the user pinching? ---
        hand_size = distance(lm[0], lm[9])
        pinch = distance(tip, thumb) / hand_size

        if not touching and pinch < PINCH_ON:
            touching = True
            scrolling = False
            touch_start_y = knuckle.y
            last_y = knuckle.y
            status = "touching"

        elif touching and pinch > PINCH_OFF:
            touching = False
            if not scrolling:
                pyautogui.click()
                status = "CLICK!"
                print("Clicked at", int(cursor_x), int(cursor_y))
            else:
                status = "hover"

        # --- While touching: scroll if the whole hand moves ---
        if touching:
            if abs(knuckle.y - touch_start_y) > MOVE_THRESHOLD:
                scrolling = True
            # Only scroll while fully pinched, so relaxing your fingers
            # on the way back doesn't scroll the page the other way.
            if scrolling and pinch < PINCH_ON:
                move = knuckle.y - last_y
                scroll_leftover += move * SCROLL_SPEED * 10
                amount = int(scroll_leftover)
                if amount != 0:
                    pyautogui.scroll(amount)
                    scroll_leftover -= amount
                if move < 0:
                    status = "scrolling UP (hand moving up)"
                elif move > 0:
                    status = "scrolling DOWN (hand moving down)"
            last_y = knuckle.y

        # --- Not touching: move the cursor ---
        else:
            box_x = min(max((tip.x - MARGIN) / (1 - 2 * MARGIN), 0), 1)
            box_y = min(max((tip.y - MARGIN) / (1 - 2 * MARGIN), 0), 1)
            cursor_x += (box_x * screen_w - cursor_x) * SMOOTHING
            cursor_y += (box_y * screen_h - cursor_y) * SMOOTHING
            pyautogui.moveTo(cursor_x, cursor_y)

        # Pink dot = hovering, green dot = touching
        color = (0, 255, 0) if touching else (255, 0, 255)
        cv2.circle(frame, (int(tip.x * w), int(tip.y * h)), 14, color, cv2.FILLED)

        # Debug text: what the app sees
        cv2.putText(frame, f"pinch: {pinch:.2f}", (20, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 255), 3)
        cv2.putText(frame, status, (20, 100),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 255), 3)

    cv2.imshow("Hand Control", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()