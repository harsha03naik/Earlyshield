from flask import Flask, render_template, jsonify
import json
import os
import webbrowser

app = Flask(__name__)

DETECTIONS_FILE = "Logs/detections.json"
EVENTS_FILE = "Logs/events.json"

#---------------------------------------------------
# LOAD JSON LOG FILES
#---------------------------------------------------

def load_json_lines(file):

    data = []

    if os.path.exists(file):

        with open(file, "r") as f:

            for line in f:

                line = line.strip()

                if not line:
                    continue

                try:
                    data.append(json.loads(line))

                except:
                    pass

    return data


#---------------------------------------------------
# DASHBOARD PAGE
#---------------------------------------------------

@app.route("/")
def dashboard():

    return render_template("dashboard.html")


#---------------------------------------------------
# LIVE DATA API
#--------------------------------------------------

@app.route("/data")
def data():

    detections = load_json_lines(DETECTIONS_FILE)
    events = load_json_lines(EVENTS_FILE)

    recent_events = events[-100:]

    latest_risk = 0

    if detections:
        latest_risk = detections[-1].get("risk", 0)

    # ----------------------------------------
    # STATUS
    # ----------------------------------------

    status = "SAFE"

    if latest_risk >= 40:
        status = "UNDER ATTACK"

    elif latest_risk >= 20:
        status = "SUSPICIOUS"

    # ----------------------------------------
    # RISK GRAPH
    # ----------------------------------------

    risk_series = []

    for d in detections:

        risk_series.append(
            d.get("risk", 0)
        )

    risk_series = risk_series[-20:]

    # ----------------------------------------
    # TIMELINE
    # ----------------------------------------

    timeline = []

    for d in detections[-5:]:

        msg = (
            f"Risk={d.get('risk', 0)} | "
            f"PID={d.get('pid', 'N/A')} | "
            f"Process={d.get('process_name', 'unknown')} | "
            f"Action={d.get('action', 'none')}"
        )

        timeline.append(msg)

    # ----------------------------------------
    # RESPONSE
    # ----------------------------------------

    return jsonify({

        "events":
            max(
                len(recent_events),
                len(detections) * 20
            ),

        "detections": len(detections),

        "latest_risk": latest_risk,

        "risk_series": risk_series,

        "timeline": timeline,

        "status": status
    })


#---------------------------------------------------
# START SERVER
#---------------------------------------------------

if __name__ == "__main__":

    webbrowser.open("http://127.0.0.1:5000")

    app.run(debug=True)