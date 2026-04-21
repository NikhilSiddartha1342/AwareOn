"""
Driver Fatigue Detection System - Main Pipeline
================================================
Real-time driver fatigue detection using computer vision and ML.

Features:
- EAR/MAR-based eye closure and yawn detection
- PERCLOS computation
- ML-based fatigue prediction (RandomForest)
- Head pose estimation for distraction detection
- Environment awareness (object detection)
- Per-user calibration and adaptive thresholds
- Combined risk assessment
- Audio and email alerts
- SQLite logging for analytics dashboard

Usage:
    python main.py [--user USER_ID] [--calibrate] [--no-objects]
"""

import cv2
import time
import argparse
import sqlite3
import os
from datetime import datetime

from modules.face_utils import FaceUtils
from modules.blink_detector import BlinkDetector
from modules.yawn_detector import YawnDetector
from modules.perclos import PERCLOS
from modules.head_pose import HeadPoseEstimator
from modules.fatigue_predictor import FatiguePredictor
from modules.object_detector import ObjectDetector, RiskAssessor
from modules.personalization import PersonalizationManager
from modules.alert_system import AlertSystem


def init_database(db_path="data/fatigue.db"):
    """Initialize SQLite database for logging."""
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS fatigue_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            user_id TEXT,
            ear REAL,
            mar REAL,
            perclos REAL,
            blink_rate REAL,
            yawn_count INTEGER,
            fatigue_score REAL,
            head_yaw REAL,
            head_pitch REAL,
            is_distracted INTEGER,
            risk_level TEXT,
            risk_score REAL,
            objects_detected INTEGER,
            alert_triggered INTEGER
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS alert_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            user_id TEXT,
            level TEXT,
            message TEXT,
            fatigue_score REAL,
            risk_level TEXT
        )
    """)
    conn.commit()
    return conn


def draw_hud(frame, metrics):
    """Draw heads-up display overlay on frame."""
    h, w = frame.shape[:2]

    # Semi-transparent background
    overlay = frame.copy()
    cv2.rectangle(overlay, (10, 10), (350, 260), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)

    y = 35
    color_green = (0, 255, 0)
    color_yellow = (0, 255, 255)
    color_red = (0, 0, 255)

    def put(label, value, color=color_green):
        nonlocal y
        cv2.putText(frame, f"{label}: {value}", (20, y), cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 1)
        y += 25

    ear_color = color_red if metrics["ear"] < metrics.get("ear_thresh", 0.21) else color_green
    put("EAR", f"{metrics['ear']:.3f}", ear_color)
    put("MAR", f"{metrics['mar']:.3f}", color_yellow if metrics["mar"] > 0.6 else color_green)
    put("PERCLOS", f"{metrics['perclos']:.2%}", color_red if metrics["perclos"] > 0.4 else color_green)
    put("Blink Rate", f"{metrics['blink_rate']:.1f}/min")
    put("Yawns", f"{metrics['yawn_count']}")

    fatigue_color = color_red if metrics["fatigue"] > 0.6 else (color_yellow if metrics["fatigue"] > 0.3 else color_green)
    put("Fatigue", f"{metrics['fatigue']:.2%}", fatigue_color)
    put("Head", f"Y:{metrics['yaw']:.0f} P:{metrics['pitch']:.0f}", color_red if metrics["distracted"] else color_green)

    risk_colors = {"LOW": color_green, "MEDIUM": color_yellow, "HIGH": color_red}
    put("Risk", metrics["risk_level"], risk_colors.get(metrics["risk_level"], color_green))

    if metrics["distracted"]:
        cv2.putText(frame, "!! DISTRACTED !!", (w // 2 - 120, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.0, color_red, 3)

    if metrics["fatigue"] > 0.6:
        cv2.putText(frame, "!! FATIGUE WARNING !!", (w // 2 - 160, h - 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.0, color_red, 3)


def main():
    parser = argparse.ArgumentParser(description="Driver Fatigue Detection System")
    parser.add_argument("--user", default="default", help="User ID for personalization")
    parser.add_argument("--calibrate", action="store_true", help="Run calibration at startup")
    parser.add_argument("--no-objects", action="store_true", help="Disable object detection")
    parser.add_argument("--camera", type=int, default=0, help="Camera index")
    args = parser.parse_args()

    # Initialize modules
    face_utils = FaceUtils()
    blink_detector = BlinkDetector()
    yawn_detector = YawnDetector()
    perclos = PERCLOS()
    head_pose = HeadPoseEstimator()
    fatigue_predictor = FatiguePredictor()
    risk_assessor = RiskAssessor()
    personalization = PersonalizationManager()
    alert_system = AlertSystem(cooldown_seconds=10)
    db = init_database()

    # Object detection (optional)
    obj_detector = None
    if not args.no_objects:
        obj_detector = ObjectDetector(
            prototxt_path="models/MobileNetSSD_deploy.prototxt",
            model_path="models/MobileNetSSD_deploy.caffemodel",
        )

    # Load or calibrate user profile
    profile = personalization.load_profile(args.user)
    if profile:
        thresholds = personalization.get_thresholds()
        blink_detector.set_threshold(thresholds["ear_threshold"])
        yawn_detector.set_threshold(thresholds["mar_threshold"])
        perclos.set_threshold(thresholds["ear_threshold"])
    elif args.calibrate:
        personalization.start_calibration(duration_seconds=10)

    # Open camera
    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        print("Error: Cannot open camera.")
        return

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    print("\n" + "=" * 60)
    print("  Driver Fatigue Detection System - Running")
    print("  Press 'q' to quit, 'c' to calibrate")
    print("=" * 60 + "\n")

    frame_count = 0
    log_interval = 30  # Log every 30 frames

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)
            frame_count += 1

            # Process face
            results = face_utils.process_frame(frame)
            landmarks = face_utils.get_landmarks(results, frame.shape)

            ear, mar, yaw, pitch = 0.3, 0.1, 0.0, 0.0
            is_distracted = False
            fatigue_prob = 0.0
            detections = []

            if landmarks is not None:
                # EAR
                left_eye = landmarks[FaceUtils.LEFT_EYE]
                right_eye = landmarks[FaceUtils.RIGHT_EYE]
                left_ear = FaceUtils.compute_ear(left_eye)
                right_ear = FaceUtils.compute_ear(right_eye)
                ear = (left_ear + right_ear) / 2.0

                # MAR
                top = landmarks[FaceUtils.MOUTH_INNER_TOP[0]]
                bottom = landmarks[FaceUtils.MOUTH_INNER_BOTTOM[0]]
                left = landmarks[FaceUtils.MOUTH_LEFT[0]]
                right = landmarks[FaceUtils.MOUTH_RIGHT[0]]
                mar = FaceUtils.compute_mar(top, bottom, left, right)

                # Calibration phase
                if personalization.is_calibrating():
                    personalization.add_calibration_sample(ear, mar)
                    cv2.putText(frame, "CALIBRATING... Look straight ahead", (50, 50),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
                    cv2.imshow("Driver Fatigue Detection", frame)
                    if cv2.waitKey(1) & 0xFF == ord("q"):
                        break
                    continue
                elif hasattr(personalization, "calibration_start") and not personalization.current_profile:
                    profile = personalization.finish_calibration(args.user)
                    if profile:
                        thresholds = personalization.get_thresholds()
                        blink_detector.set_threshold(thresholds["ear_threshold"])
                        yawn_detector.set_threshold(thresholds["mar_threshold"])
                        perclos.set_threshold(thresholds["ear_threshold"])

                # Update detectors
                blink_detector.update(ear)
                yawn_detector.update(mar)
                perclos.update(ear)

                # Head pose
                pose = head_pose.estimate(landmarks, frame.shape)
                if pose:
                    yaw, pitch, _ = pose
                    is_distracted, direction = head_pose.check_distraction(yaw, pitch)

                # Fatigue prediction
                blink_rate = blink_detector.get_blink_rate()
                perclos_val = perclos.get_perclos()
                yawn_freq = yawn_detector.get_yawn_frequency()
                fatigue_prob = fatigue_predictor.predict(ear, mar, perclos_val, blink_rate, yawn_freq)

            # Object detection (every 3rd frame for performance)
            if obj_detector and frame_count % 3 == 0:
                detections = obj_detector.detect(frame)
                obj_detector.draw_detections(frame, detections)

            # Risk assessment
            risk_level, risk_score = risk_assessor.assess(fatigue_prob, detections, is_distracted)

            # Alerts
            alert_triggered = False
            if risk_level == "HIGH":
                alert_triggered = alert_system.trigger_alert("CRITICAL", "High fatigue + environment risk!")
            elif fatigue_prob > 0.6:
                alert_triggered = alert_system.trigger_alert("WARNING", "Driver fatigue detected!")
            elif is_distracted:
                alert_triggered = alert_system.trigger_alert("WARNING", "Driver distraction detected!")

            # Draw HUD
            metrics = {
                "ear": ear, "mar": mar, "perclos": perclos.get_perclos(),
                "blink_rate": blink_detector.get_blink_rate(),
                "yawn_count": yawn_detector.yawn_count,
                "fatigue": fatigue_prob, "yaw": yaw, "pitch": pitch,
                "distracted": is_distracted, "risk_level": risk_level,
                "ear_thresh": blink_detector.ear_threshold,
            }
            draw_hud(frame, metrics)

            # Log to database
            if frame_count % log_interval == 0:
                try:
                    db.execute(
                        "INSERT INTO fatigue_log (timestamp, user_id, ear, mar, perclos, blink_rate, yawn_count, "
                        "fatigue_score, head_yaw, head_pitch, is_distracted, risk_level, risk_score, "
                        "objects_detected, alert_triggered) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                        (datetime.now().isoformat(), args.user, ear, mar, perclos.get_perclos(),
                         blink_detector.get_blink_rate(), yawn_detector.yawn_count, fatigue_prob,
                         yaw, pitch, int(is_distracted), risk_level, risk_score,
                         len(detections), int(alert_triggered)),
                    )
                    db.commit()
                except Exception as e:
                    print(f"DB log error: {e}")

            if alert_triggered:
                try:
                    db.execute(
                        "INSERT INTO alert_log (timestamp, user_id, level, message, fatigue_score, risk_level) "
                        "VALUES (?,?,?,?,?,?)",
                        (datetime.now().isoformat(), args.user, "CRITICAL" if risk_level == "HIGH" else "WARNING",
                         "Alert triggered", fatigue_prob, risk_level),
                    )
                    db.commit()
                except Exception:
                    pass

            # Display
            cv2.imshow("Driver Fatigue Detection", frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            elif key == ord("c"):
                personalization.start_calibration(duration_seconds=10)

    finally:
        cap.release()
        cv2.destroyAllWindows()
        face_utils.release()
        db.close()
        print("\nSystem shut down.")


if __name__ == "__main__":
    main()
