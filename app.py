from flask import Flask, render_template, jsonify
import json
import os

app = Flask(__name__)

DETECTIONS_FILE = "Logs/detections.json"
EVENTS_FILE = "Logs/events.json"


def load_json_lines(file):
    data = []
    if os.path.exists(file):
        with open(file) as f:
            for line in f:
                try:
                    data.append(json.loads(line))
                except:
                    pass
    return data


@app.route("/")
def dashboard():
    return render_template("dashboard.html")


@app.route("/data")
def data():
    detections = load_json_lines(DETECTIONS_FILE)
    events = load_json_lines(EVENTS_FILE)

    latest_risk = detections[-1]["risk"] if detections else 0

    return jsonify({
        "events": len(events),
        "detections": len(detections),
        "latest_risk": latest_risk,
        "risk_series": [d["risk"] for d in detections][-50:]
    })


if __name__ == "__main__":
    app.run(debug=True)