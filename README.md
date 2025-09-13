# COGNITIVE-EYEWEAR
# 🕶️ Cognitive Eyewear System

An AI-powered **assistive vision system** for the visually impaired, built using:
- **ESP32-CAM** (for live video feed)
- **Arduino + Ultrasonic & LiDAR sensors** (for distance measurement)
- **YOLOv8 object detection** (for identifying objects in real-time)
- **Speech feedback** (via `pyttsx3`)

The system captures frames from the ESP32-CAM, detects objects using YOLOv8, measures distance with sensors, and provides **voice alerts** about nearby obstacles.

---

## ✨ Features
- 🎥 Real-time video stream from ESP32-CAM  
- 🧠 YOLOv8 object detection  
- 📏 Distance estimation with **Ultrasonic & LiDAR**  
- 🔊 Voice guidance with context-based alerts  
- ⚡ Multithreaded Arduino monitoring for smooth performance  

---

## 🛠️ Requirements

### Hardware
- ESP32-CAM (set up to provide snapshots over HTTP)
- Arduino (connected to Ultrasonic + LiDAR sensors)
- USB cable for Arduino
- Speakers or headphones for audio output

### Software
- Python 3.8+
- Required Python packages (see `requirements.txt`)

Install dependencies:
```bash
pip install -r requirements.txt
