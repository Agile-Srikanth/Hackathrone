import os
import numpy as np
import pandas as pd
from pathlib import Path
from tensorflow.keras.models import Sequential  # pyright: ignore[reportMissingImports]
from tensorflow.keras.layers import LSTM, Dense, Dropout  # pyright: ignore[reportMissingImports]
from tensorflow.keras.optimizers import Adam  # pyright: ignore[reportMissingImports]
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import joblib

# --------------------------
# Step 1: Setup Data Directory
# --------------------------
print("🔹 Loading all CSVs from data/ ...")

BASE_DIR = Path(__file__).resolve().parent
data_dir = BASE_DIR / "data"
data_dir.mkdir(parents=True, exist_ok=True)

# --------------------------
# Step 2: Load User CSVs
# --------------------------
files = [f for f in os.listdir(data_dir) if f.endswith(".csv")]

if not files:
    print("❌ Error: No user CSV files found in 'data/' folder.")
    exit()

print(f"📂 Found {len(files)} CSV files: {files}")

# Automatically assign numeric labels for each user file
user_labels = {}
frames = []
for idx, file in enumerate(files):
    user_label = idx  # assign numeric ID
    user_labels[file] = user_label
    df = pd.read_csv(data_dir / file)
    df["user"] = user_label
    frames.append(df)

df = pd.concat(frames, ignore_index=True)
print(f"✅ Combined total samples: {len(df)}")

# --------------------------
# Step 3: Clean and Scale Data
# --------------------------
numeric_cols = ["dwell_time", "flight_time", "mouse_dx", "mouse_dy"]

for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

X = df[numeric_cols].values
y = df["user"].values

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# --------------------------
# Step 4: Create Sequential Input for LSTM
# --------------------------
SEQ_LEN = 20  # Number of events per sequence

def create_sequences(X, y, seq_len):
    sequences, labels = [], []
    for i in range(len(X) - seq_len):
        sequences.append(X[i:i+seq_len])
        labels.append(y[i+seq_len])
    return np.array(sequences), np.array(labels)

X_seq, y_seq = create_sequences(X_scaled, y, SEQ_LEN)

if len(X_seq) == 0:
    print("❌ Not enough data to form sequences. Try collecting more samples.")
    exit()

X_train, X_test, y_train, y_test = train_test_split(
    X_seq, y_seq, test_size=0.2, random_state=42, stratify=y_seq
)

# --------------------------
# Step 5: Define LSTM Model
# --------------------------
print(f"🧠 Training LSTM on {len(X_train)} sequences...")

model = Sequential([
    LSTM(64, input_shape=(SEQ_LEN, len(numeric_cols)), return_sequences=True),
    Dropout(0.3),
    LSTM(32),
    Dropout(0.3),
    Dense(16, activation="relu"),
    Dense(len(user_labels), activation="softmax")  # multi-user classification
])

model.compile(optimizer=Adam(learning_rate=0.001), loss="sparse_categorical_crossentropy", metrics=["accuracy"])

# --------------------------
# Step 6: Train Model
# --------------------------
history = model.fit(
    X_train, y_train,
    validation_data=(X_test, y_test),
    epochs=25,
    batch_size=32,
    verbose=1
)

# --------------------------
# Step 7: Save Model, Scaler, and Labels
# --------------------------
model.save(BASE_DIR / "model_lstm.h5")
joblib.dump(scaler, BASE_DIR / "scaler.pkl")
joblib.dump(user_labels, BASE_DIR / "user_labels.pkl")

print("\n✅ Training Complete.")
print("💾 Saved: 'model_lstm.h5', 'scaler.pkl', and 'user_labels.pkl'")
