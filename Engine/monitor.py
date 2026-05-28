from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import time
import json
import os
import psutil

LOG_FILE = os.path.join(os.path.dirname(__file__), "../Logs/events.json")


def get_process_info():
    try:
        p = psutil.Process()
        return p.pid, p.name()
    except:
        return None, "unknown"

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

    def on_modified(self, event):
        if not event.is_directory:
            self.log_event("modified", event.src_path)

    def on_created(self, event):
        if not event.is_directory:
            self.log_event("created", event.src_path)

    def on_moved(self, event):
        self.log_event("renamed", event.dest_path)

def start_monitor(path):
    event_handler = FileMonitor()
    observer = Observer()
    observer.schedule(event_handler, path, recursive=True)

    observer.start()
    print("EARLYSHIELD Monitor Running...")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()

    observer.join()