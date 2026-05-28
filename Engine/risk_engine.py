def calculate_risk(features):

    risk = 0

    if features["write_rate"] > 50:
        risk += 30

    if features["rename_rate"] > 20:
        risk += 20

    # high entropy indicates randomized file names (ransomware behavior)
    if features["entropy"] > 4.0:
        risk += 25

    return risk
