"""Blink detection using EAR (Eye Aspect Ratio)."""
import time
from collections import deque


class BlinkDetector:
    """Detects blinks and calculates blink rate."""

    def __init__(self, ear_threshold=0.21, consec_frames=2):
        self.ear_threshold = ear_threshold
        self.consec_frames = consec_frames
        self.frame_counter = 0
        self.blink_count = 0
        self.blink_timestamps = deque(maxlen=300)
        self.is_blinking = False

    def update(self, ear):
        """Update blink state with current EAR value."""
        blink_detected = False
        if ear < self.ear_threshold:
            self.frame_counter += 1
            self.is_blinking = True
        else:
            if self.frame_counter >= self.consec_frames:
                self.blink_count += 1
                self.blink_timestamps.append(time.time())
                blink_detected = True
            self.frame_counter = 0
            self.is_blinking = False
        return blink_detected

    def get_blink_rate(self, window_seconds=60):
        """Get blinks per minute over the specified window."""
        now = time.time()
        cutoff = now - window_seconds
        recent = [t for t in self.blink_timestamps if t > cutoff]
        elapsed = min(window_seconds, now - self.blink_timestamps[0]) if self.blink_timestamps else window_seconds
        if elapsed < 1:
            return 0.0
        return len(recent) * (60.0 / elapsed)

    def set_threshold(self, threshold):
        self.ear_threshold = threshold
