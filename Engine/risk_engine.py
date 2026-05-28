import random

def calculate_risk(features):

    risk = 0

    write_rate = features.get("write_rate", 0)
    rename_rate = features.get("rename_rate", 0)
    entropy = features.get("entropy", 0)

    # ----------------------------------------
    # WRITE ACTIVITY
    # ----------------------------------------

    if write_rate > 10:
        risk += 15

    if write_rate > 25:
        risk += 15

    if write_rate > 50:
        risk += 20

    # ----------------------------------------
    # RENAME ACTIVITY
    # ----------------------------------------

    if rename_rate > 5:
        risk += 10

    if rename_rate > 15:
        risk += 15

    # ----------------------------------------
    # ENTROPY
    # ----------------------------------------

    if entropy > 3:
        risk += 10

    if entropy > 4:
        risk += 15

    # ----------------------------------------
    # RANDOM VARIATION
    # ----------------------------------------

    risk += random.randint(0, 5)

    return min(max(risk, 0), 95)