"""Object detection for environment awareness using MobileNet SSD."""
import cv2
import numpy as np
import os


class ObjectDetector:
    """Lightweight object detection using MobileNet SSD (Caffe model)."""

    CLASSES = [
        "background", "aeroplane", "bicycle", "bird", "boat", "bottle",
        "bus", "car", "cat", "chair", "cow", "diningtable", "dog",
        "horse", "motorbike", "person", "pottedplant", "sheep", "sofa",
        "train", "tvmonitor"
    ]

    RELEVANT_CLASSES = {"car", "bus", "motorbike", "bicycle", "person", "train"}

    def __init__(self, prototxt_path=None, model_path=None, confidence_threshold=0.4):
        self.confidence_threshold = confidence_threshold
        self.net = None

        if prototxt_path and model_path and os.path.exists(prototxt_path) and os.path.exists(model_path):
            self.net = cv2.dnn.readNetFromCaffe(prototxt_path, model_path)
            print("[ObjectDetector] MobileNet SSD loaded.")
        else:
            print("[ObjectDetector] Model files not found. Object detection disabled.")
            print("  Download MobileNet SSD from:")
            print("  - Prototxt: https://raw.githubusercontent.com/chuanqi305/MobileNet-SSD/master/deploy.prototxt")
            print("  - Caffemodel: https://drive.google.com/file/d/0B3gersZ2cHIxVFI1RE9ZQ2hrSTQ/view")

    def detect(self, frame):
        """Detect objects in frame. Returns list of (class_name, confidence, bbox)."""
        if self.net is None:
            return []

        h, w = frame.shape[:2]
        blob = cv2.dnn.blobFromImage(cv2.resize(frame, (300, 300)), 0.007843, (300, 300), 127.5)
        self.net.setInput(blob)
        detections = self.net.forward()

        results = []
        for i in range(detections.shape[2]):
            confidence = detections[0, 0, i, 2]
            if confidence > self.confidence_threshold:
                class_id = int(detections[0, 0, i, 1])
                class_name = self.CLASSES[class_id] if class_id < len(self.CLASSES) else "unknown"
                if class_name in self.RELEVANT_CLASSES:
                    box = detections[0, 0, i, 3:7] * np.array([w, h, w, h])
                    results.append((class_name, float(confidence), box.astype(int)))
        return results

    def draw_detections(self, frame, detections):
        """Draw bounding boxes on frame."""
        for class_name, conf, (x1, y1, x2, y2) in detections:
            color = (0, 255, 0) if class_name != "person" else (0, 255, 255)
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            label = f"{class_name}: {conf:.2f}"
            cv2.putText(frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)


class RiskAssessor:
    """Combines fatigue score and environment detection into risk level."""

    def __init__(self):
        self.risk_level = "LOW"

    def assess(self, fatigue_prob, detections, is_distracted=False):
        """Assess combined risk. Returns risk level string and score."""
        env_risk = 0.0
        if detections:
            persons = sum(1 for d in detections if d[0] == "person")
            vehicles = sum(1 for d in detections if d[0] in ("car", "bus", "motorbike", "train"))
            env_risk = min(1.0, persons * 0.3 + vehicles * 0.15)

        distraction_penalty = 0.3 if is_distracted else 0.0
        combined = fatigue_prob * 0.5 + env_risk * 0.3 + distraction_penalty * 0.2

        if combined > 0.7:
            self.risk_level = "HIGH"
        elif combined > 0.4:
            self.risk_level = "MEDIUM"
        else:
            self.risk_level = "LOW"

        return self.risk_level, combined
