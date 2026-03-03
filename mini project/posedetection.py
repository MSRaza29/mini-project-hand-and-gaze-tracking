import cv2
import mediapipe as mp
import numpy as np
import pyttsx3
import math

# Initialize
mp_pose = mp.solutions.pose
pose = mp_pose.Pose()
mp_draw = mp.solutions.drawing_utils
engine = pyttsx3.init()

cap = cv2.VideoCapture(0)
wCam, hCam = 1280, 720
cap.set(3, wCam)
cap.set(4, hCam)

# State variables
left_counter = 0
right_counter = 0
left_stage = "down"
right_stage = "down"
voice_feedback_enabled = True

def speak(text):
    if voice_feedback_enabled:
        engine.say(text)
        engine.runAndWait()

def calculate_angle(a, b, c):
    """Calculates angle between 3 points (in degrees)."""
    a = np.array(a)  # shoulder
    b = np.array(b)  # elbow
    c = np.array(c)  # wrist

    radians = np.arctan2(c[1]-b[1], c[0]-b[0]) - np.arctan2(a[1]-b[1], a[0]-b[0])
    angle = np.abs(radians * 180.0 / np.pi)

    if angle > 180.0:
        angle = 360 - angle
    return angle

while True:
    success, img = cap.read()
    if not success:
        break

    img = cv2.flip(img, 1)
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = pose.process(imgRGB)

    if results.pose_landmarks:
        lm = results.pose_landmarks.landmark

        # Get landmarks for both arms
        l_shoulder = [lm[11].x * wCam, lm[11].y * hCam]
        l_elbow = [lm[13].x * wCam, lm[13].y * hCam]
        l_wrist = [lm[15].x * wCam, lm[15].y * hCam]

        r_shoulder = [lm[12].x * wCam, lm[12].y * hCam]
        r_elbow = [lm[14].x * wCam, lm[14].y * hCam]
        r_wrist = [lm[16].x * wCam, lm[16].y * hCam]

        # Calculate angles
        left_angle = calculate_angle(l_shoulder, l_elbow, l_wrist)
        right_angle = calculate_angle(r_shoulder, r_elbow, r_wrist)

        # Draw angles
        cv2.putText(img, f"L:{int(left_angle)}", tuple(np.int32(l_elbow)), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(img, f"R:{int(right_angle)}", tuple(np.int32(r_elbow)), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        # LEFT arm rep counter
        if left_angle > 160:
            if left_stage == "up":
                left_stage = "down"
                left_counter += 1
        if left_angle < 45:
            if left_stage == "down":
                left_stage = "up"

        # RIGHT arm rep counter
        if right_angle > 160:
            if right_stage == "up":
                right_stage = "down"
                right_counter += 1
        if right_angle < 45:
            if right_stage == "down":
                right_stage = "up"

        # Draw lines for left arm
        cv2.line(img, tuple(np.int32(l_shoulder)), tuple(np.int32(l_elbow)), (0, 255, 0), 4)
        cv2.line(img, tuple(np.int32(l_elbow)), tuple(np.int32(l_wrist)), (0, 255, 0), 4)

        # Draw lines for right arm
        cv2.line(img, tuple(np.int32(r_shoulder)), tuple(np.int32(r_elbow)), (0, 255, 0), 4)
        cv2.line(img, tuple(np.int32(r_elbow)), tuple(np.int32(r_wrist)), (0, 255, 0), 4)

    # Display counters
    cv2.putText(img, f"Left Reps: {left_counter}", (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
    cv2.putText(img, f"Right Reps: {right_counter}", (20, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)

    cv2.imshow("Bicep Curl Tracker", img)

    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break
    elif key == ord('e') or key == ord('E'):
        voice_feedback_enabled = not voice_feedback_enabled
        print(f"Voice feedback {'enabled' if voice_feedback_enabled else 'disabled'}.")

cap.release()
cv2.destroyAllWindows()
