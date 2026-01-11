import cv2
import time
from alert_system import send_alert

cap = cv2.VideoCapture(0)
first_frame = None
last_alert_time = 0

def generate_frames(on_alert=None):
    global first_frame, last_alert_time

    while True:
        success, frame = cap.read()
        if not success:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (21, 21), 0)

        if first_frame is None:
            first_frame = gray
            continue

        diff = cv2.absdiff(first_frame, gray)
        thresh = cv2.threshold(diff, 25, 255, cv2.THRESH_BINARY)[1]
        thresh = cv2.dilate(thresh, None, iterations=2)

        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        for c in contours:
            if cv2.contourArea(c) > 6000:
                current_time = time.time()
                if current_time - last_alert_time > 5:
                    print("🚨 Unwanted activity detected")
                    send_alert("Main Street - Zone 3")
                    if on_alert:
                        on_alert()
                    last_alert_time = current_time

        ret, buffer = cv2.imencode(".jpg", frame)
        frame = buffer.tobytes()

        yield (b"--frame\r\n"
               b"Content-Type: image/jpeg\r\n\r\n" + frame + b"\r\n")
