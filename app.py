from flask import Flask, render_template, request, jsonify
import csv
import os
from datetime import datetime

app = Flask(__name__)

LOG_FILE = "logs.csv"
latest_alert = None   # ✅ GLOBAL VARIABLE


# ===============================
# CSV SETUP
# ===============================
if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, mode="w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Time", "Message", "Priority", "Action"])

# ===============================
# GLOBAL VARIABLES
# ===============================
latest_app_alert = None
latest_alert = None   # 🔥 THIS WAS NEVER SET PROPERLY

# ===============================
# ROUTES
# ===============================
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/log", methods=["POST"])
def log_action():
    data = request.get_json()

    time = datetime.now().strftime("%H:%M:%S")
    message = data.get("message")
    priority = data.get("priority")
    action = data.get("action")

    with open(LOG_FILE, mode="a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([time, message, priority, action])

    return jsonify({"status": "logged"}), 200
@app.route("/system_alert", methods=["POST"])
def system_alert():
    global latest_alert

    data = request.get_json()
    message = data.get("message")
    priority = data.get("priority")
    reason = data.get("reason")

    # ✅ STORE ALERT FOR BROWSER
    latest_alert = {
        "message": message,
        "priority": priority,
        "reason": reason
    }

    # log to csv
    time = datetime.now().strftime("%H:%M:%S")
    with open(LOG_FILE, mode="a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([time, message, priority, "System Alert"])

    return jsonify({"status": "alert sent"}), 200



# ===============================
# 🔥 APP OPENED FROM SYSTEM
# ===============================
@app.route("/app-opened", methods=["POST"])
def app_opened():
    global latest_alert

    data = request.get_json()
    app_name = data.get("app")

    # 🔥 CREATE ALERT FOR UI
    latest_alert = {
        "message": f"{app_name} opened",
        "priority": "MEDIUM",
        "reason": "New application execution detected"
    }

    # log to csv
    time = datetime.now().strftime("%H:%M:%S")
    with open(LOG_FILE, mode="a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([time, app_name, "MEDIUM", "Detected"])

    return jsonify({"status": "received"}), 200


# ===============================
# 🔥 SEND ALERT TO BROWSER
# ===============================
@app.route("/system_alert_check")
def system_alert_check():
    global latest_alert
    if latest_alert:
        temp = latest_alert
        latest_alert = None
        return jsonify(temp)
    return jsonify({})


# ===============================
# RUN SERVER
# ===============================
if __name__ == "__main__":
    app.run(debug=True)
