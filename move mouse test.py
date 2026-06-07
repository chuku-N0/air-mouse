import cv2
import mediapipe as mp
import pyautogui as pag

pag.FAILSAFE = True

screen_w = 2560
screen_h = 1440

sensitivity = 1.5
prev_x, prev_y = 0, 0
smoothing = 5

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

while True:
    success, img = cap.read()
    if not success or img is None:
        print("Camera read failed — exiting")
        break

    # Optional: mirror so thumb logic matches user's view
    img = cv2.flip(img, 1)

    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    if results.multi_hand_landmarks:
        hand_landmarks = results.multi_hand_landmarks[0]
        landmarks = hand_landmarks.landmark
        fingers = []

        # Thumb (flip logic above may affect this)
        fingers.append(1 if landmarks[4].x < landmarks[3].x else 0)

        # Other fingers
        tips = [8, 12, 16, 20]
        pips = [6, 10, 14, 18]
        for tip, pip in zip(tips, pips):
            fingers.append(1 if landmarks[tip].y < landmarks[pip].y else 0)

        print(fingers)
        if fingers == [0,1,1,0,0]:
            pag.click()
        if fingers == [0,1,0,0,0]:
            x = landmarks[8].x # index fingertip x
            y = landmarks[8].y # index fingertip y
            screen_x = screen_w * x*sensitivity
            screen_y = screen_h * y*sensitivity

            curr_x = prev_x + (screen_x - prev_x) / smoothing
            curr_y = prev_y + (screen_y - prev_y) / smoothing

            pag.moveTo(curr_x, curr_y)
            prev_x, prev_y = curr_x, curr_y
    cv2.imshow("Hand Tracking", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()