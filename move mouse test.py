import cv2
import mediapipe as mp
import pyautogui as pag

pagFAILSAFE = True

screen_w = 1366
screen_h = 768

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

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

        mp_draw.draw_landmarks(img, hand_landmarks, mp_hands.HAND_CONNECTIONS)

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
            screen_x = screen_w * x
            screen_y = screen_h * y

            pag.moveTo(screen_x, screen_y)
    cv2.imshow("Hand Tracking", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()