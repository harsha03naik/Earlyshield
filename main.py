from Engine.monitor import start_monitor
from Engine.feature_engine import extract_process_features, WINDOW_SECONDS
from Engine.risk_engine import calculate_risk
from Engine.ml_engine import predict
from Engine.containment import suspend_process

import time
import threading
import json
import os

# ---------------------------------------------------
# CONFIG
# ---------------------------------------------------
TEST_FOLDER = r"C:\EARLYSHIELD_TEST"
LOG_FILE = "Logs/events.json"
DETECTIONS_FILE = "Logs/detections.json"

DETECTION_THRESHOLD = 30
LOOP_INTERVAL = 5

CURRENT_PID = os.getpid()

print("EARLYSHIELD starting...")
print(f"Monitoring folder: {TEST_FOLDER}")

# ---------------------------------------------------
# PREPARE ENV
# ---------------------------------------------------
os.makedirs("Logs", exist_ok=True)

# Ensure detection file exists
if not os.path.exists(DETECTIONS_FILE):
    open(DETECTIONS_FILE, "w").close()

# Ensure test folder exists
if not os.path.exists(TEST_FOLDER):
    os.makedirs(TEST_FOLDER)
    for i in range(1, 4):
        open(os.path.join(TEST_FOLDER, f"file{i}.txt"), "w").close()

# ---------------------------------------------------
# START MONITOR
# ---------------------------------------------------
monitor_thread = threading.Thread(target=start_monitor, args=(TEST_FOLDER,))
monitor_thread.daemon = True
monitor_thread.start()

# ---------------------------------------------------
# DETECTION LOOP
# ---------------------------------------------------
try:
    while True:

        process_features = extract_process_features(LOG_FILE)

        for pid, features in process_features.items():

            risk = calculate_risk(features)
            pname = features.get("process_name", "unknown")

            print(f"PID {pid} ({pname}): Risk Score {risk}")

            if risk > DETECTION_THRESHOLD:

                pred, prob = predict(features)
                print(f"ML Prediction for PID {pid}: label={pred}, confidence={prob:.2f}")

                if pred == 1:
                    print(f"⚠ Possible Ransomware Detected in PID {pid} ({pname})")

                    action = "none"

                    # ---- SELF-PROTECTION ----
                    if pid != CURRENT_PID:
                        try:
                            suspend_process(pid)
                            action = "process_suspended"
                        except Exception as e:
                            print("Containment failed:", e)
                            action = "containment_failed"
                    else:
                        print("Skipping containment (self-protection)")
                        action = "self_protection_skip"

                    # ---- SAFE JSON LOGGING ----
                    safe_features = {}
                    for k, v in features.items():
                        try:
                            safe_features[k] = float(v) if isinstance(v, (int, float)) else str(v)
                        except:
                            safe_features[k] = str(v)

                    detection = {
                        "time": float(time.time()),
                        "pid": int(pid) if isinstance(pid, int) else -1,
                        "process_name": str(pname),
                        "features": safe_features,
                        "risk": int(risk),
                        "prediction": int(pred),
                        "probability": float(prob),
                        "action": action
                    }

                    with open(DETECTIONS_FILE, "a") as f:
                        f.write(json.dumps(detection) + "\n")

        # ---------------------------------------------------
        # LOG ROTATION (keep only recent events)
        # ---------------------------------------------------
        now = time.time()
        recent_events = []

        if os.path.exists(LOG_FILE):
            with open(LOG_FILE, "r") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        e = json.loads(line)
                        if now - e.get("time", 0) <= WINDOW_SECONDS:
                            recent_events.append(e)
                    except json.JSONDecodeError:
                        continue

            with open(LOG_FILE, "w") as f:
                for e in recent_events:
                    f.write(json.dumps(e) + "\n")

        time.sleep(LOOP_INTERVAL)

except KeyboardInterrupt:
    print("\nEARLYSHIELD stopped safely.")