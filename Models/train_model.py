import os
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib

# Get current folder path
BASE_DIR = os.path.dirname(__file__)

# Load dataset
csv_path = os.path.join(BASE_DIR, "training_data.csv")
data = pd.read_csv(csv_path)

# Features and labels
X = data[["write_rate", "rename_rate", "entropy"]]
y = data["label"]

# Train model
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X, y)

# Save model
model_path = os.path.join(BASE_DIR, "ransomware_model.pkl")
joblib.dump(model, model_path)

print("✅ Model trained successfully!")
print(f"✅ Model saved at: {model_path}")