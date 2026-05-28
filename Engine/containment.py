import shutil
import os

QUARANTINE_DIR = "Quarantine"

os.makedirs(QUARANTINE_DIR, exist_ok=True)

# ---------------------------------------------------
# SIMULATED CONTAINMENT
# ---------------------------------------------------

def suspend_process(pid):

    try:

        print(
            f"[SIMULATED CONTAINMENT] "
            f"Suspended PID {pid}"
        )

    except Exception as e:

        print("Containment error:", e)

# ---------------------------------------------------
# QUARANTINE FILE
# ---------------------------------------------------

def quarantine_file(filepath):

    try:

        if os.path.exists(filepath):

            filename = os.path.basename(filepath)

            dest = os.path.join(
                QUARANTINE_DIR,
                filename
            )

            shutil.move(filepath, dest)

            print(f"[QUARANTINED] {filename}")

    except Exception as e:

        print("Quarantine error:", e)