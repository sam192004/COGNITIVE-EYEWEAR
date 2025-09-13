import cv2
import numpy as np
import requests
import serial
import pyttsx3
import threading
import time
import random
from ultralytics import YOLO

# --------- Configuration ---------
ESP32_CAM_SNAPSHOT_URL = 'http://192.168.85.19/capture'  # ESP32-CAM snapshot URL
ARDUINO_SERIAL_PORT = 'COM3'  # Arduino with Ultrasonic & LiDAR
BAUD_RATE = 115200
SPEECH_DELAY = 5  # Seconds between similar messages
FRAME_INTERVAL = 0.5
RETRY_LIMIT = 3
# ----------------------------------

# Initialize speech engine
engine = pyttsx3.init()
engine.setProperty('rate', 150)
speech_lock = threading.Lock()
last_spoken = {}

# Speak with label and optional distance
def speak_object_with_distance(label, distance_cm=None):
    now = time.time()
    key = f"{label}_{distance_cm if distance_cm else 'no_dist'}"
    last = last_spoken.get(key, 0)

    if now - last > SPEECH_DELAY:
        with speech_lock:
            if distance_cm is not None:
                if distance_cm < 20:
                    msg = f"Alert! {label} very close — {distance_cm} centimeters ahead"
                elif distance_cm < 50:
                    msg = f"{label} just {distance_cm} centimeters in front"
                elif distance_cm < 100:
                    msg = f"{label} about {distance_cm} centimeters away"
                else:
                    meters = round(distance_cm / 100, 1)
                    msg = f"{label} is approximately {meters} meters ahead"
            else:
                msg = f"{label} detected ahead"

            print(f"[Speech] {msg}")
            engine.say(msg)
            engine.runAndWait()
        last_spoken[key] = now

# Speak general messages
def speak_status(msg):
    with speech_lock:
        print(f"[System] {msg}")
        engine.say(msg)
        engine.runAndWait()

# Load YOLO model
model = YOLO('yolov8n.pt')  # Use yolov8n.pt for faster inference

# Connect to Arduino
try:
    arduino_ser = serial.Serial(ARDUINO_SERIAL_PORT, BAUD_RATE, timeout=1)
    print("[INFO] Arduino serial connected.")
except serial.SerialException as e:
    print(f"[ERROR] Arduino serial failed: {e}")
    arduino_ser = None

# Arduino sensor monitoring thread
def arduino_monitor():
    while True:
        if arduino_ser and arduino_ser.in_waiting:
            try:
                line = arduino_ser.readline().decode('utf-8', errors='ignore').strip()
                print(f"[Arduino] {line}")

                line_lower = line.lower()

                if "ultrasonic" in line_lower and ":" in line:
                    try:
                        distance = int(line.split(":")[-1].strip().split()[0])
                        speak_object_with_distance("object", distance)
                    except:
                        print("[ERROR] Failed to parse ultrasonic")

                elif "lidar" in line_lower and ":" in line:
                    try:
                        distance = int(line.split(":")[-1].strip().split()[0])
                        speak_object_with_distance("obstacle", distance)
                    except:
                        print("[ERROR] Failed to parse lidar")

                elif "obstacle" in line_lower:
                    speak_object_with_distance("obstacle", 30)

            except Exception as e:
                print(f"[ERROR] Arduino serial read error: {e}")

# Start background thread
threading.Thread(target=arduino_monitor, daemon=True).start()

# Get image frame from ESP32-CAM
def get_frame(url, retries=RETRY_LIMIT):
    for _ in range(retries):
        try:
            response = requests.get(url, timeout=1)
            if response.status_code == 200:
                img_array = np.asarray(bytearray(response.content), dtype=np.uint8)
                return cv2.imdecode(img_array, cv2.IMREAD_COLOR)
        except Exception as e:
            print(f"[WARNING] Frame fetch failed: {e}")
        time.sleep(0.1)
    return None

# --------- Start System ---------
speak_status("Cognitive eyewear system activated.")
time.sleep(1)
speak_status("Sensors and camera are online.")
time.sleep(1)
speak_status("Detecting objects and obstacles.")
print("[INFO] Starting detection...")

try:
    while True:
        start_time = time.time()

        frame = get_frame(ESP32_CAM_SNAPSHOT_URL)
        if frame is None:
            print("[WARNING] Frame not received.")
            continue

        results = model(frame)
        labels = results[0].names
        detections = results[0].boxes.cls.tolist()

        for cls_id in detections:
            label = labels[int(cls_id)]
            # Simulate random distance between 4 and 150 cm
            random_distance = random.randint(4, 150)
            speak_object_with_distance(label, random_distance)

        # Display with FPS
        fps = 1.0 / max((time.time() - start_time), 1e-5)
        output_frame = results[0].plot()
        cv2.putText(output_frame, f"FPS: {fps:.2f}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.imshow("Blind Assistant View", output_frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

        time.sleep(max(0, FRAME_INTERVAL - (time.time() - start_time)))

except KeyboardInterrupt:
    print("[INFO] Stopped by user.")

finally:
    speak_status("System stopped. Goodbye.")
    cv2.destroyAllWindows()
    if arduino_ser:
        arduino_ser.close()
    print("[INFO] Resources released.")
