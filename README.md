# Driver Fatigue Detection System

A production-grade, real-time driver fatigue detection system using computer vision and machine learning.

## Features

- **ML-Based Fatigue Prediction** — RandomForest classifier using EAR, MAR, PERCLOS, blink rate, and yawn frequency
- **Head Pose & Attention Tracking** — 3D head orientation via solvePnP for distraction detection
- **Environment Awareness** — MobileNet SSD object detection for vehicles and pedestrians
- **Personalization** — Per-user calibration with adaptive thresholds
- **Analytics Dashboard** — Flask + Chart.js real-time visualization
- **Combined Risk Assessment** — Fatigue + environment + distraction → risk level
- **Alert System** — Audio beep + optional email alerts

## Project Structure

```
driver-fatigue-system/
├── main.py                    # Main real-time pipeline
├── requirements.txt           # Python dependencies
├── modules/
│   ├── face_utils.py          # MediaPipe FaceMesh + EAR/MAR
│   ├── blink_detector.py      # Blink detection & rate
│   ├── yawn_detector.py       # Yawn detection & frequency
│   ├── perclos.py             # PERCLOS computation
│   ├── head_pose.py           # Head pose estimation
│   ├── fatigue_predictor.py   # ML fatigue prediction
│   ├── object_detector.py     # Object detection + risk assessment
│   ├── personalization.py     # User calibration & profiles
│   └── alert_system.py        # Audio & email alerts
├── scripts/
│   └── train_model.py         # Train the ML model
├── dashboard/
│   ├── app.py                 # Flask dashboard server
│   └── templates/
│       └── dashboard.html     # Dashboard UI
├── models/                    # Trained models (generated)
├── profiles/                  # User profiles (generated)
└── data/                      # SQLite database (generated)
```

## Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Train the ML model
python scripts/train_model.py

# 3. Run the system
python main.py

# 4. (Optional) Run with calibration
python main.py --calibrate --user john

# 5. (Optional) Start the dashboard
python dashboard/app.py
# Visit http://localhost:5000
```

## Controls

- **q** — Quit
- **c** — Start calibration

## Object Detection (Optional)

Download MobileNet SSD files into `models/`:
- [deploy.prototxt](https://raw.githubusercontent.com/chuanqi305/MobileNet-SSD/master/deploy.prototxt)
- [MobileNetSSD_deploy.caffemodel](https://drive.google.com/file/d/0B3gersZ2cHIxVFI1RE9ZQ2hrSTQ/view)

## Deployment Suggestions

- **Edge device**: Raspberry Pi 4 + USB camera with model quantization
- **Cloud**: Docker container with RTSP stream input
- **Fleet management**: Add MQTT/WebSocket for real-time telemetry
