from pynput import keyboard, mouse
import time
import pandas as pd
from pathlib import Path

username = input("Enter your name: ").strip()
user_id = input("Enter your ID: ").strip()
print("\n🎯 Simulated Login Session: Type anything (3–4 lines). Press ESC to stop.\n")

PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

records = []
key_press_times = {}
last_release_time = None
session_id = int(time.time())
typed_text = ""

def on_key_press(key):
    global typed_text
    try:
        key_char = key.char
        key_press_times[key_char] = time.time()
        typed_text += key_char
        print(key_char, end="", flush=True)
    except AttributeError:
        if key == keyboard.Key.space:
            typed_text += " "
            print(" ", end="", flush=True)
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
            "dwell_time": round(dwell, 4),
            "flight_time": round(flight, 4),
            "mouse_dx": 0,
            "mouse_dy": 0
        })
        key_press_times.pop(k, None)

    if key == keyboard.Key.esc:
        return False

keyboard_listener = keyboard.Listener(on_press=on_key_press, on_release=on_key_release)
keyboard_listener.start()
keyboard_listener.join()

if len(records) > 0:
    df = pd.DataFrame(records)
    filename = f"{username}_{user_id}_test.csv"
    save_path = DATA_DIR / filename
    df.to_csv(save_path, index=False, encoding="utf-8-sig")
    print(f"\n✅ Test data saved: {save_path}")
else:
    print("\n⚠ No data recorded. Try typing before pressing ESC.")
