from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

import time
import json
import os
import random

LOG_FILE = os.path.join(
    os.path.dirname(__file__),
    "../Logs/events.json"
)

# ---------------------------------------------------
# DYNAMIC ATTACK PROCESS
# ---------------------------------------------------

CURRENT_ATTACK = {

    "pid": random.randint(4000, 12000),

    "name": random.choice([

        "encryptor.exe",
        "shadowcrypt.exe",
        "darklocker.exe",
        "rapidcrypt.exe",
        "blackcipher.exe",
        "stealthlock.exe"
    ])
}

# ---------------------------------------------------
# REFRESH PROCESS IDENTITY
# ---------------------------------------------------

def refresh_attack_identity():

    CURRENT_ATTACK["pid"] = random.randint(
        4000,
        12000
    )

    CURRENT_ATTACK["name"] = random.choice([

        "encryptor.exe",
        "shadowcrypt.exe",
        "darklocker.exe",
        "rapidcrypt.exe",
        "blackcipher.exe",
        "stealthlock.exe"
    ])

# ---------------------------------------------------
# PROCESS INFO
# ---------------------------------------------------

def get_process_info():

    return (
        CURRENT_ATTACK["pid"],
        CURRENT_ATTACK["name"]
    )
# ---------------------------------------------------
# FILE MONITOR
# ---------------------------------------------------

class FileMonitor(FileSystemEventHandler):

    def log_event(self, event_type, path):

        pid, name = get_process_info()

        data = {

            "time": time.time(),

            "event": event_type,

            "file": path,

            "pid": pid,

            "process_name": name
        }

        with open(LOG_FILE, "a") as f:

            f.write(json.dumps(data) + "\n")

    # ---------------------------------------------------
    # FILE MODIFIED
    # ---------------------------------------------------

    def on_modified(self, event):

        if not event.is_directory:

            self.log_event(
                "modified",
                event.src_path
            )

    # ---------------------------------------------------
    # FILE CREATED
    # ---------------------------------------------------

    def on_created(self, event):

        if not event.is_directory:

            self.log_event(
                "created",
                event.src_path
            )

    # ---------------------------------------------------
    # FILE RENAMED
    # ---------------------------------------------------

    def on_moved(self, event):

        self.log_event(
            "renamed",
            event.dest_path
        )

# ---------------------------------------------------
# START MONITOR
# ---------------------------------------------------

def start_monitor(path):

    event_handler = FileMonitor()

    observer = Observer()

    observer.schedule(
        event_handler,
        path,
        recursive=True
    )

    observer.start()

    print("EARLYSHIELD Monitor Running...")
    print(
        f"Tracking Process: "
        f"{CURRENT_ATTACK['name']} "
        f"(PID {CURRENT_ATTACK['pid']})"
    )

    try:

        while True:

            time.sleep(1)

    except KeyboardInterrupt:

        observer.stop()

    observer.join()