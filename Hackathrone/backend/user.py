from pynput import keyboard, mouse
import time
import pandas as pd
from pathlib import Path
import webbrowser

# ---------- User Info ----------
username = input("Enter your name: ").strip()
user_id = input("Enter your ID: ").strip()
print("\n🎯 Logging started... Type anything. Press ESC to stop recording.\n")

# ---------- Configuration ----------
PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

records = []
key_press_times = {}
last_release_time = None
session_id = int(time.time())
typed_text = ""

# ---------------- Keyboard Handlers ----------------
def on_key_press(key):
    global typed_text
    try:
        key_char = key.char
        key_press_times[key_char] = time.time()
        typed_text += key_char
        print(key_char, end="", flush=True)
    except AttributeError:
        key_str = str(key)
        key_press_times[key_str] = time.time()
        if key == keyboard.Key.space:
            typed_text += " "
            print(" ", end="", flush=True)
        elif key == keyboard.Key.backspace:
            typed_text = typed_text[:-1]
            print("\r" + typed_text + " ", end="", flush=True)
        elif key == keyboard.Key.enter:
            typed_text += "\n"
            print()

def on_key_release(key):
    global last_release_time
    try:
        k = key.char
    except AttributeError:
        k = str(key)

    press_time = key_press_times.get(k)
    if press_time:
        dwell = time.time() - press_time
        flight = 0.0
        if last_release_time:
            flight = press_time - last_release_time
        last_release_time = time.time()

        records.append({
            "username": username,
            "user_id": user_id,
            "session_id": session_id,
            "timestamp": round(time.time(), 3),
            "key": k,
            "typed_text": typed_text.strip(),
            "dwell_time": round(dwell, 4),
            "flight_time": round(flight, 4),
            "mouse_dx": "",
            "mouse_dy": ""
        })
        key_press_times.pop(k, None)

    if key == keyboard.Key.esc:
        return False

# ---------------- Mouse Handlers ----------------
def on_move(x, y):
    records.append({
        "username": username,
        "user_id": user_id,
        "session_id": session_id,
        "timestamp": round(time.time(), 3),
        "key": "",
        "typed_text": typed_text.strip(),
        "dwell_time": "",
        "flight_time": "",
        "mouse_dx": x,
        "mouse_dy": y
    })

def on_click(x, y, button, pressed):
    if pressed:
        records.append({
            "username": username,
            "user_id": user_id,
            "session_id": session_id,
            "timestamp": round(time.time(), 3),
            "key": str(button),
            "typed_text": typed_text.strip(),
            "dwell_time": "",
            "flight_time": "",
            "mouse_dx": x,
            "mouse_dy": y
        })

# ---------------- Start Listeners ----------------
keyboard_listener = keyboard.Listener(on_press=on_key_press, on_release=on_key_release)
mouse_listener = mouse.Listener(on_move=on_move, on_click=on_click)

keyboard_listener.start()
mouse_listener.start()
keyboard_listener.join()

if mouse_listener.running:
    mouse_listener.stop()
    mouse_listener.join(timeout=1.0)

# ---------------- Save or Append Data ----------------
if len(records) == 0:
    print("\n⚠ No events recorded. Try typing or moving the mouse before pressing ESC.")
else:
    df_new = pd.DataFrame(records)

    # Check if a CSV exists for this user_id
    existing_files = list(DATA_DIR.glob(f"*_{user_id}.csv"))
    if existing_files:
        save_path = existing_files[0]
        print(f"\n📂 Existing user detected — appending data to: {save_path.name}")
        try:
            old_df = pd.read_csv(save_path)
            combined_df = pd.concat([old_df, df_new], ignore_index=True)
            combined_df.to_csv(save_path, index=False, encoding="utf-8-sig")
        except Exception as e:
            print(f"❌ Error appending to existing file: {e}")
    else:
        filename = f"{username}_{user_id}.csv"
        save_path = DATA_DIR / filename
        df_new.to_csv(save_path, index=False, encoding="utf-8-sig")
        print(f"\n🆕 New user detected — created file: {save_path.name}")

    print(f"\n✅ Data saved successfully to:\n{save_path}")
    if save_path.exists():
        try:
            webbrowser.open(str(save_path))
        except Exception as e:
            print(f"⚠ Could not auto-open file: {e}")