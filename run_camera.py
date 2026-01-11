from camera import start_camera
from alert_system import send_alert

def trigger_alert():
    send_alert("Main Street")

start_camera(trigger_alert)

