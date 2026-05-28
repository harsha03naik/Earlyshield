import json
import numpy as np
import os
import time
from collections import defaultdict

# UPGRADE 1: Sliding Time-Window Detection
WINDOW_SECONDS = 20

def calculate_entropy(data):

    if len(data) == 0:
        return 0

    prob = [data.count(c) / len(data) for c in set(data)]
    entropy = -sum(p * np.log2(p) for p in prob)

    return entropy


def extract_features(log_file):
    """
    UPGRADE 1: Analyze only recent activity within WINDOW_SECONDS.
    Detects bursts of behavior rather than cumulative counts.
    """
    if not os.path.exists(log_file):
        return {"write_rate": 0, "rename_rate": 0, "entropy": 0}

    now = time.time()
    events = []

    with open(log_file) as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    e = json.loads(line)
                    # Only consider recent events within the time window
                    if now - e.get("time", 0) <= WINDOW_SECONDS:
                        events.append(e)
                except json.JSONDecodeError:
                    pass  # skip invalid JSON lines

    write_count = sum(1 for e in events if e["event"] == "modified")
    rename_count = sum(1 for e in events if e["event"] == "renamed")

    # calculate entropy of file paths to detect randomization
    file_paths = [e["file"] for e in events]
    path_string = "".join(file_paths)
    entropy_score = calculate_entropy(path_string)

    return {
        "write_rate": write_count,
        "rename_rate": rename_count,
        "entropy": entropy_score
    }


def extract_process_features(log_file):
    """
    UPGRADE 3: Process-Based Risk Scoring
    Calculate risk per process separately.
    Groups file system events by process ID and calculates behavioral features.
    """
    if not os.path.exists(log_file):
        return {}

    now = time.time()
    process_events = defaultdict(list)

    with open(log_file) as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    e = json.loads(line)
                    # Only consider recent events within the time window
                    if now - e.get("time", 0) <= WINDOW_SECONDS:
                        pid = e.get("pid")
                        if pid is not None:
                            process_events[pid].append(e)
                except json.JSONDecodeError:
                    pass

    features = {}

    for pid, events in process_events.items():
        write_count = sum(1 for e in events if e["event"] == "modified")
        rename_count = sum(1 for e in events if e["event"] == "renamed")

        paths = [e["file"] for e in events]
        entropy_score = calculate_entropy("".join(paths))

        features[pid] = {
            "write_rate": write_count,
            "rename_rate": rename_count,
            "entropy": entropy_score,
            "process_name": events[0].get("process_name", "unknown") if events else "unknown"
        }

    return features
