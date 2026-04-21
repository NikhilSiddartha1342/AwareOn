# 🚗 Driver Fatigue Detection System — Complete Setup Guide

> A step-by-step guide for absolute beginners to set up and run this project on **Windows**, **macOS**, or **Linux**.

---

## 📋 Table of Contents

1. [Prerequisites](#1-prerequisites)
2. [Install Python](#2-install-python)
3. [Download the Project](#3-download-the-project)
4. [Set Up a Virtual Environment](#4-set-up-a-virtual-environment)
5. [Install Dependencies](#5-install-dependencies)
6. [Download the Object Detection Model](#6-download-the-object-detection-model)
7. [Train the ML Model](#7-train-the-ml-model)
8. [Run the Main System](#8-run-the-main-system)
9. [Run the Analytics Dashboard](#9-run-the-analytics-dashboard)
10. [Understanding the System](#10-understanding-the-system)
11. [Troubleshooting](#11-troubleshooting)
12. [Project Structure](#12-project-structure)

---

## 1. Prerequisites

Before starting, make sure you have:

- ✅ A computer with a **webcam** (built-in or USB)
- ✅ **Internet connection** (for downloading packages)
- ✅ At least **2 GB free disk space**
- ✅ **Python 3.8 or higher** (we'll install this below)

---

## 2. Install Python

### Windows
1. Go to [python.org/downloads](https://www.python.org/downloads/)
2. Download the latest Python 3.x installer
3. **IMPORTANT**: During installation, check the box that says **"Add Python to PATH"**
4. Click "Install Now"
5. Verify installation: Open **Command Prompt** (search "cmd" in Start menu) and type:
   ```
   python --version
   ```
   You should see something like `Python 3.11.5`

### macOS
1. Open **Terminal** (search "Terminal" in Spotlight)
2. Install Homebrew (if not installed):
   ```bash
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   ```
3. Install Python:
   ```bash
   brew install python
   ```
4. Verify:
   ```bash
   python3 --version
   ```

### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
python3 --version
```

---

## 3. Download the Project

### Option A: Download the ZIP
1. Download the `driver-fatigue-system.zip` file
2. Extract/Unzip it to a folder you can easily find (e.g., Desktop or Documents)
3. Open a terminal/command prompt and navigate to the folder:

**Windows:**
```
cd C:\Users\YourName\Desktop\driver-fatigue-system
```

**macOS/Linux:**
```bash
cd ~/Desktop/driver-fatigue-system
```

### Option B: If you have the folder already
Just open a terminal and `cd` into the project folder.

---

## 4. Set Up a Virtual Environment

A virtual environment keeps this project's packages separate from other Python projects.

### Windows
```
python -m venv venv
venv\Scripts\activate
```
You should see `(venv)` at the beginning of your command prompt.

### macOS / Linux
```bash
python3 -m venv venv
source venv/bin/activate
```
You should see `(venv)` at the beginning of your terminal prompt.

> **Note:** Every time you open a new terminal to work on this project, you need to activate the virtual environment again using the `activate` command above.

---

## 5. Install Dependencies

With your virtual environment activated, run:

```bash
pip install -r requirements.txt
```

This installs:
- `opencv-python` — Camera and image processing
- `mediapipe` — Face detection and facial landmarks
- `scikit-learn` — Machine learning model
- `flask` — Web dashboard server
- `numpy` — Math operations
- `scipy` — Scientific computing
- `joblib` — Model saving/loading

**If you get errors:**
- Try: `pip install --upgrade pip` first, then retry
- On macOS, if `mediapipe` fails: `pip install mediapipe --no-cache-dir`
- On Linux, you may need: `sudo apt install python3-dev libgl1-mesa-glx`

---

## 6. Download the Object Detection Model

The system uses MobileNet SSD for detecting vehicles and pedestrians. You need two files:

1. **Download the model files:**
   - Go to: https://github.com/chuanqi305/MobileNet-SSD
   - Download `MobileNetSSD_deploy.prototxt` and `MobileNetSSD_deploy.caffemodel`
   
   **Or use these direct links:**
   ```bash
   # Create models directory if it doesn't exist
   mkdir -p models

   # Download prototxt
   curl -L -o models/MobileNetSSD_deploy.prototxt https://raw.githubusercontent.com/chuanqi305/MobileNet-SSD/master/deploy.prototxt

   # Download caffemodel (~23MB)
   curl -L -o models/MobileNetSSD_deploy.caffemodel https://drive.google.com/uc?export=download&id=0B3gersZ2cHIxRm5PMWRoTkdHdHc
   ```

   > **If the caffemodel download doesn't work:** Search "MobileNetSSD_deploy.caffemodel download" on Google and place it in the `models/` folder.

2. **Verify the files exist:**
   ```
   ls models/
   ```
   You should see:
   ```
   MobileNetSSD_deploy.prototxt
   MobileNetSSD_deploy.caffemodel
   ```

> **⚠️ Note:** If you skip this step, the system will still run but without the object/hazard detection feature. It will show a warning and continue.

---

## 7. Train the ML Model

Before running the main system, you need to train the fatigue prediction model:

```bash
python scripts/train_model.py
```

**What this does:**
- Generates synthetic training data (simulated fatigue scenarios)
- Trains a Random Forest classifier
- Saves the trained model to `models/fatigue_model.pkl`
- Saves the data scaler to `models/scaler.pkl`

**Expected output:**
```
Generating synthetic training data...
Training Random Forest model...
Model accuracy: ~0.95
Model saved to models/fatigue_model.pkl
Scaler saved to models/scaler.pkl
```

---

## 8. Run the Main System

Now you're ready to run the fatigue detection system!

```bash
python main.py
```

### What Happens:
1. **Calibration Phase (10 seconds):**
   - The system will open your webcam
   - Look straight at the camera with your eyes open normally
   - It measures your baseline eye and mouth metrics
   - A progress bar shows calibration progress

2. **Detection Phase:**
   - After calibration, the system enters real-time monitoring
   - You'll see a video feed with overlays showing:
     - **EAR** (Eye Aspect Ratio) — how open your eyes are
     - **MAR** (Mouth Aspect Ratio) — yawn detection
     - **PERCLOS** — percentage of time eyes are closed
     - **Fatigue Score** — 0 to 1 (higher = more fatigued)
     - **Head Pose** — yaw/pitch/roll angles
     - **Attention Status** — "Attentive" or "Distracted"
     - **Risk Level** — Combined fatigue + environment risk

3. **Alerts:**
   - If fatigue is detected, you'll hear a beep sound
   - High-risk situations trigger louder/more urgent alerts

### Controls:
- Press **`q`** to quit the system
- Press **`c`** to re-calibrate

### Test It:
- **Close your eyes** for 2-3 seconds → fatigue score increases
- **Yawn** (open mouth wide) → yawn detection triggers
- **Look away** from the camera → distraction alert
- **Look down** → simulates phone usage, triggers alert

---

## 9. Run the Analytics Dashboard

The dashboard shows historical data from your detection sessions.

### Step 1: Make sure you've run the main system at least once
(So there's data in the database)

### Step 2: Start the dashboard server
Open a **new terminal** (keep the first one for the main system), navigate to the project folder, activate the virtual environment, and run:

**Windows:**
```
cd C:\Users\YourName\Desktop\driver-fatigue-system
venv\Scripts\activate
python dashboard/app.py
```

**macOS/Linux:**
```bash
cd ~/Desktop/driver-fatigue-system
source venv/bin/activate
python dashboard/app.py
```

### Step 3: Open the dashboard
Open your web browser and go to:
```
http://localhost:5000
```

### What You'll See:
- 📈 **Fatigue Score Timeline** — How fatigue changed over time
- 🔔 **Alerts Per Session** — Number of alerts triggered
- 🥱 **Yawn Frequency** — How often yawning was detected
- 📊 **Daily Trends** — Fatigue patterns across days

---

## 10. Understanding the System

### Key Metrics

| Metric | What It Measures | Normal Range |
|--------|-----------------|--------------|
| **EAR** | How open your eyes are | 0.20 – 0.30 |
| **MAR** | How open your mouth is | < 0.5 (closed) |
| **PERCLOS** | % time eyes closed in last 60s | < 15% |
| **Blink Rate** | Blinks per minute | 15-20 |
| **Fatigue Score** | Overall fatigue probability | 0.0 – 1.0 |

### Alert Levels

| Level | Fatigue Score | Action |
|-------|--------------|--------|
| 🟢 Normal | 0.0 – 0.3 | No alert |
| 🟡 Mild | 0.3 – 0.6 | Warning beep |
| 🔴 High | 0.6 – 1.0 | Urgent alert + logging |

### How Risk Assessment Works

The system combines:
1. **Driver State** — Fatigue score from ML model
2. **Environment** — Objects detected (vehicles, pedestrians)
3. **Attention** — Head pose and gaze direction

```
Final Risk = Driver Fatigue × 0.5 + Environment Risk × 0.3 + Distraction × 0.2
```

---

## 11. Troubleshooting

### ❌ "No module named 'cv2'"
```bash
pip install opencv-python
```

### ❌ "No module named 'mediapipe'"
```bash
pip install mediapipe
```

### ❌ Camera not opening / black screen
- Make sure no other app is using your webcam (Zoom, Teams, etc.)
- Try changing the camera index in `main.py`:
  ```python
  cap = cv2.VideoCapture(1)  # Try 1 instead of 0
  ```

### ❌ "Model file not found"
- Make sure you ran `python scripts/train_model.py` first
- Check that `models/fatigue_model.pkl` exists

### ❌ Very slow / laggy video
- Close other applications
- Reduce resolution in `main.py`:
  ```python
  cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
  cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
  ```

### ❌ MediaPipe face not detected
- Ensure good lighting (face the light source)
- Position yourself 30-60 cm from the camera
- Make sure your full face is visible

### ❌ Flask dashboard won't start
- Make sure port 5000 is not in use
- Try: `python dashboard/app.py --port 8080` and visit `http://localhost:8080`

### ❌ Permission errors on macOS
- Grant camera permission: System Preferences → Privacy → Camera

---

## 12. Project Structure

```
driver-fatigue-system/
├── main.py                      # 🚀 Main entry point — run this!
├── requirements.txt             # 📦 Python dependencies
├── README.md                    # 📖 Project overview
│
├── modules/                     # 🧩 Core detection modules
│   ├── face_utils.py            #    Face landmark extraction
│   ├── blink_detector.py        #    Eye blink detection (EAR)
│   ├── yawn_detector.py         #    Yawn detection (MAR)
│   ├── perclos.py               #    PERCLOS calculation
│   ├── fatigue_predictor.py     #    ML-based fatigue prediction
│   ├── head_pose.py             #    Head pose & attention tracking
│   ├── object_detector.py       #    Environment object detection
│   ├── alert_system.py          #    Alert triggers (beep/email)
│   └── personalization.py       #    User calibration & profiles
│
├── dashboard/                   # 📊 Analytics dashboard
│   ├── app.py                   #    Flask web server
│   └── templates/
│       └── dashboard.html       #    Dashboard UI
│
├── scripts/                     # 🔧 Utility scripts
│   └── train_model.py           #    Train the ML model
│
├── models/                      # 🤖 Trained models (created after training)
│   ├── fatigue_model.pkl        #    Random Forest model
│   └── scaler.pkl               #    Feature scaler
│
└── data/                        # 💾 Data storage
    ├── fatigue.db               #    SQLite database (created at runtime)
    └── user_profiles/           #    Per-user calibration data
```

---

## 🎓 Quick Start Summary

```bash
# 1. Navigate to project
cd driver-fatigue-system

# 2. Create & activate virtual environment
python -m venv venv
source venv/bin/activate        # macOS/Linux
# venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Train the model
python scripts/train_model.py

# 5. Run the system
python main.py

# 6. (Optional) Run dashboard in a new terminal
python dashboard/app.py
# Then open http://localhost:5000
```

---

**Happy detecting! 🚗💤➡️🚨**
