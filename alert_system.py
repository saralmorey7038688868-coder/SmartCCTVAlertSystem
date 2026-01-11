import os
from twilio.rest import Client

# ---------------------------
# LOAD TWILIO CREDENTIALS
# ---------------------------
ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_NUMBER = os.getenv("TWILIO_PHONE_NUMBER")

# Validate credentials
if not ACCOUNT_SID or not AUTH_TOKEN or not TWILIO_NUMBER:
    print("⚠ Twilio credentials not found in environment variables")
    client = None
else:
    client = Client(ACCOUNT_SID, AUTH_TOKEN)

# ---------------------------
# ACTIVE USERS (MOBILE NUMBERS)
# ---------------------------
active_users = []


def register_user(mobile):
    """
    Register a mobile number for receiving SMS alerts
    """
    if mobile not in active_users:
        active_users.append(mobile)
        print(f"📱 User registered for alerts: {mobile}")
    else:
        print(f"ℹ User already registered: {mobile}")


def send_alert(location):
    """
    Send emergency SMS alert to all registered users
    """
    if not client:
        print("❌ Twilio client not initialized. Cannot send SMS.")
        return

    if not active_users:
        print("⚠ No active users to notify")
        return

    for user in active_users:
        try:
            client.messages.create(
                body=(
                    "🚨 EMERGENCY ALERT 🚨\n"
                    f"Unwanted activity detected at:\n📍 {location}\n\n"
                    "Please stay alert and safe."
                ),
                from_=TWILIO_NUMBER,
                to="+91" + user
            )
            print(f"✅ SMS sent successfully to {user}")

        except Exception as e:
            print(f"❌ Failed to send SMS to {user}: {e}")
