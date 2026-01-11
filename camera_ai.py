import cv2
import imutils
from alert_system import send_alert

def start_camera_detection():
    camera = cv2.VideoCapture(0)
    first_frame = None

    while True:
        ret, frame = camera.read()
        if not ret:
            break

        frame = imutils.resize(frame, width=500)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (21, 21), 0)

        if first_frame is None:
            first_frame = gray
            continue

        delta = cv2.absdiff(first_frame, gray)
        thresh = cv2.threshold(delta, 25, 255, cv2.THRESH_BINARY)[1]
        thresh = cv2.dilate(thresh, None, iterations=2)

        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        for c in contours:
            if cv2.contourArea(c) > 1500:
                send_alert("Main Street")
                cv2.rectangle(frame, *cv2.boundingRect(c), (0,0,255), 2)

        cv2.imshow("AI CCTV Detection", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    camera.release()
    cv2.destroyAllWindows()
