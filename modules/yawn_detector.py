"""Yawn detection using MAR (Mouth Aspect Ratio)."""
import time
from collections import deque


class YawnDetector:
    """Detects yawns and tracks yawn frequency."""

    def __init__(self, mar_threshold=0.6, consec_frames=10):
        self.mar_threshold = mar_threshold
        self.consec_frames = consec_frames
        self.frame_counter = 0
        self.yawn_count = 0
        self.yawn_timestamps = deque(maxlen=100)
        self.is_yawning = False

    def update(self, mar):
        """Update yawn state with current MAR value."""
        yawn_detected = False
        if mar > self.mar_threshold:
            self.frame_counter += 1
            if self.frame_counter >= self.consec_frames and not self.is_yawning:
                self.is_yawning = True
                self.yawn_count += 1
                self.yawn_timestamps.append(time.time())
                yawn_detected = True
        else:
            self.frame_counter = 0
            self.is_yawning = False
        return yawn_detected

    def get_yawn_frequency(self, window_seconds=300):
        """Get yawns per 5-minute window."""
        now = time.time()
        cutoff = now - window_seconds
        recent = [t for t in self.yawn_timestamps if t > cutoff]
        return len(recent)

    def set_threshold(self, threshold):
        self.mar_threshold = threshold
