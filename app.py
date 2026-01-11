from flask import (
    Flask, render_template, request,
    redirect, url_for, flash,
    Response, session
)
from camera import generate_frames
from database import get_db, create_table
from alert_system import register_user, send_alert
from functools import wraps

app = Flask(__name__)
app.secret_key = "secret123"  # move to env variable in production

# Create DB table at startup
create_table()

# ---------------------------
# DEMO MONITORING DATA
# ---------------------------
active_users = ["Ravi", "Sneha", "Amit"]
current_location = "Main Street - Zone 3"
alert_status = False


# ---------------------------
# LOGIN REQUIRED DECORATOR
# ---------------------------
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user" not in session:
            flash("Please login first")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function


# ---------------------------
# ALERT TRIGGER FUNCTION
# ---------------------------
def trigger_alert():
    global alert_status
    alert_status = True
    print("🚨 ALERT: Unwanted activity detected!")
    send_alert(current_location)


# ---------------------------
# LOGIN PAGE
# ---------------------------
@app.route("/", methods=["GET", "POST"])
def login():
    # If already logged in → go home
    if "user" in session:
        return redirect(url_for("home"))

    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        )
        user = cursor.fetchone()
        conn.close()

        if user:
            session["user"] = email
            session.permanent = True  # 🔥 FIX: login works after tab close
            flash("Login successful")
            return redirect(url_for("home"))
        else:
            flash("Invalid email or password")

    return render_template("login.html")


# ---------------------------
# REGISTER PAGE
# ---------------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")

        if password != confirm_password:
            flash("Passwords do not match")
            return redirect(url_for("register"))

        conn = get_db()
        cursor = conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO users (email, password) VALUES (?, ?)",
                (email, password)
            )
            conn.commit()
            flash("Account created successfully! Please login.")
            return redirect(url_for("login"))
        except:
            flash("User already exists")
        finally:
            conn.close()

    return render_template("register.html")


# ---------------------------
# HOME PAGE
# ---------------------------
@app.route("/home")
@login_required
def home():
    return render_template("home.html")


# ---------------------------
# DASHBOARD PAGE
# ---------------------------
@app.route("/dashboard", methods=["GET", "POST"])
@login_required
def dashboard():

    if request.method == "POST":
        mobile = request.form.get("mobile")

        if mobile:
            register_user(mobile)
            flash("📱 Mobile registered for SMS alerts")

    return render_template(
        "dashboard.html",
        users=active_users,
        location=current_location,
        alert=alert_status
    )


# ---------------------------
# START MONITORING PAGE
# ---------------------------
@app.route("/start_monitoring")
@login_required
def start_monitoring():
    return render_template(
        "monitoring.html",
        users=active_users,
        location=current_location,
        alert=alert_status
    )


# ---------------------------
# LIVE VIDEO FEED
# ---------------------------
@app.route("/video_feed")
@login_required
def video_feed():
    return Response(
        generate_frames(trigger_alert),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )


# ---------------------------
# MANUAL EMERGENCY ALERT
# ---------------------------
@app.route("/manual-alert")
@login_required
def manual_alert():
    send_alert(current_location)
    flash("🚨 Emergency alert sent successfully!")
    return redirect(url_for("dashboard"))


# ---------------------------
# LOGOUT
# ---------------------------
@app.route("/logout")
@login_required
def logout():
    session.clear()
    flash("Logged out successfully")
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)
