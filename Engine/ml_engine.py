import joblib
import os
import pandas as pd

model_path = os.path.join(os.path.dirname(__file__), "../Models/ransomware_model.pkl")
model = joblib.load(model_path)

def predict(features):
    # Use DataFrame with proper feature names (fixes sklearn warning)
    X = pd.DataFrame([{
        "write_rate": float(features.get("write_rate", 0)),
        "rename_rate": float(features.get("rename_rate", 0)),
        "entropy": float(features.get("entropy", 0))
    }])

    prediction = model.predict(X)[0]
    probability = model.predict_proba(X)[0][1]

    return int(prediction), float(probability)