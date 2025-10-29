import numpy as np
import pandas as pd
from tensorflow.keras.models import load_model # pyright: ignore[reportMissingImports]
import joblib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

model = load_model(BASE_DIR / "model_lstm.h5")
scaler = joblib.load(BASE_DIR / "scaler.pkl")
user_labels = joblib.load(BASE_DIR / "user_labels.pkl")
label_to_user = {v: k for k, v in user_labels.items()}

print("🔍 Available test files:")
test_files = [f for f in DATA_DIR.glob("*_test.csv")]
for i, f in enumerate(test_files):
    print(f"{i+1}. {f.name}")

choice = int(input("\nEnter the number of the test file to verify: ")) - 1
test_file = test_files[choice]
print(f"\n📂 Loading: {test_file.name}")

df = pd.read_csv(test_file)
numeric_cols = ["dwell_time", "flight_time", "mouse_dx", "mouse_dy"]
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

X = df[numeric_cols].values
X_scaled = scaler.transform(X)

SEQ_LEN = 20
def create_sequences(X, seq_len):
    seqs = []
    for i in range(len(X) - seq_len):
        seqs.append(X[i:i+seq_len])
    return np.array(seqs)

X_seq = create_sequences(X_scaled, SEQ_LEN)

if len(X_seq) == 0:
    print("❌ Not enough data for verification.")
    exit()

pred_probs = model.predict(X_seq)
pred_labels = np.argmax(pred_probs, axis=1)
final_label = np.bincount(pred_labels).argmax()

pred_user_file = label_to_user[final_label]

print(f"\n🧠 Predicted User File: {pred_user_file}")
if pred_user_file.split("_")[1].split(".")[0] == test_file.stem.split("_")[1]:
    print("✅ Verification Successful — Identity MATCHES the trained user.")
else:
    print("🚨 Verification Failed — This typing pattern matches another user.")
