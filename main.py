from Engine.monitor import start_monitor
from Engine.feature_engine import extract_process_features
from Engine.risk_engine import calculate_risk
from Engine.ml_engine import predict
from Engine.containment import suspend_process, quarantine_file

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

DETECTION_THRESHOLD = 15
LOOP_INTERVAL = 2

CURRENT_PID = os.getpid()

# Prevent repeated alerts
LAST_DETECTION = {}

print("EARLYSHIELD starting...")
print(f"Monitoring folder: {TEST_FOLDER}")

# ---------------------------------------------------
# PREPARE ENVIRONMENT
# ---------------------------------------------------

os.makedirs("Logs", exist_ok=True)
os.makedirs("Quarantine", exist_ok=True)

# Clear old logs

open(LOG_FILE, "w").close()
open(DETECTIONS_FILE, "w").close()

# Ensure test folder exists

if not os.path.exists(TEST_FOLDER):

    os.makedirs(TEST_FOLDER)

# ---------------------------------------------------
# START MONITOR THREAD
# ---------------------------------------------------

monitor_thread = threading.Thread(
    target=start_monitor,
    args=(TEST_FOLDER,)
)

monitor_thread.daemon = True
monitor_thread.start()

# ---------------------------------------------------
# MAIN DETECTION LOOP
# ---------------------------------------------------

try:

    while True:

        # ----------------------------------------
        # EXTRACT PROCESS FEATURES
        # ----------------------------------------

        process_features = extract_process_features(
            LOG_FILE
        )

        # ----------------------------------------
        # PROCESS EACH PID
        # ----------------------------------------

        for pid, features in process_features.items():

            risk = calculate_risk(features)

            pname = features.get(
                "process_name",
                "unknown"
            )

            print(
                f"PID {pid} ({pname}) "
                f": Risk Score {risk}"
            )

            print(f"[FEATURES] {features}")
            print(f"[RISK] {risk}")

            # ----------------------------------------
            # THRESHOLD CHECK
            # ----------------------------------------

            if risk > DETECTION_THRESHOLD:

                pred, prob = predict(features)

                print(
                    f"ML Prediction for PID {pid}: "
                    f"label={pred}, "
                    f"confidence={prob:.2f}"
                )

                # ----------------------------------------
                # HYBRID DETECTION
                # ----------------------------------------

                if pred == 1 or risk >= 50:

                    current_time = time.time()

                    # ----------------------------------------
                    # COOLDOWN
                    # ----------------------------------------

                    if pid in LAST_DETECTION:

                        if (
                            current_time -
                            LAST_DETECTION[pid]
                            < 10
                        ):

                            continue

                    LAST_DETECTION[pid] = current_time

                    print(
                        f"⚠ Possible Ransomware "
                        f"Detected in PID {pid} ({pname})"
                    )

                    action = "none"

                    # ----------------------------------------
                    # CONTAINMENT
                    # ----------------------------------------

                    if pid != CURRENT_PID:

                        try:

                            suspend_process(pid)

                            action = "process_suspended"

                            # --------------------------------
                            # QUARANTINE FILES
                            # --------------------------------

                            try:

                                quarantined = set()

                                if os.path.exists(LOG_FILE):

                                    with open(
                                        LOG_FILE,
                                        "r"
                                    ) as logf:

                                        for line in logf:

                                            try:

                                                event = json.loads(
                                                    line
                                                )

                                                filepath = event.get(
                                                    "file"
                                                )

                                                if (
                                                    filepath and
                                                    os.path.exists(filepath) and
                                                    filepath not in quarantined
                                                ):

                                                    print(
                                                        f"Attempting quarantine: "
                                                        f"{filepath}"
                                                    )

                                                    quarantine_file(
                                                        filepath
                                                    )

                                                    quarantined.add(
                                                        filepath
                                                    )

                                            except Exception as e:

                                                print(
                                                    "Quarantine event error:",
                                                    e
                                                )

                            except Exception as e:

                                print(
                                    "Quarantine failed:",
                                    e
                                )

                        except Exception as e:

                            print(
                                "Containment failed:",
                                e
                            )

                            action = "containment_failed"

                    else:

                        print(
                            "Skipping containment "
                            "(self-protection)"
                        )

                        action = "self_protection_skip"

                    # ----------------------------------------
                    # SAFE FEATURE SERIALIZATION
                    # ----------------------------------------

                    safe_features = {}

                    for k, v in features.items():

                        try:

                            safe_features[k] = (

                                float(v)

                                if isinstance(
                                    v,
                                    (int, float)
                                )

                                else str(v)
                            )

                        except:

                            safe_features[k] = str(v)

                    # ----------------------------------------
                    # DETECTION RECORD
                    # ----------------------------------------

                    detection = {

                        "time": float(time.time()),

                        "pid":
                            int(pid)
                            if isinstance(pid, int)
                            else -1,

                        "process_name": str(pname),

                        "features": safe_features,

                        "risk": int(risk),

                        "prediction": int(pred),

                        "probability": float(prob),

                        "action": action
                    }

                    # ----------------------------------------
                    # SAVE DETECTION
                    # ----------------------------------------

                    with open(
                        DETECTIONS_FILE,
                        "a"
                    ) as f:

                        f.write(
                            json.dumps(detection)
                            + "\n"
                        )

                    print(
                        "[DETECTION SAVED]"
                    )

        # ----------------------------------------
        # WAIT
        # ----------------------------------------

        time.sleep(LOOP_INTERVAL)

# ---------------------------------------------------
# SAFE EXIT
# ---------------------------------------------------

except KeyboardInterrupt:

    print("\nEARLYSHIELD stopped safely.")