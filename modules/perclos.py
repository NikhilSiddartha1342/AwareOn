"""PERCLOS - Percentage of Eye Closure over time."""
from collections import deque
import time


class PERCLOS:
    """Calculates PERCLOS metric over a sliding window."""

    def __init__(self, window_seconds=60, threshold=0.21):
        self.window_seconds = window_seconds
        self.threshold = threshold
        self.samples = deque(maxlen=1800)  # ~30fps * 60s

    def update(self, ear):
        """Record whether eyes are closed at this frame."""
        closed = 1.0 if ear < self.threshold else 0.0
        self.samples.append((time.time(), closed))

    def get_perclos(self):
        """Return PERCLOS value (0.0 to 1.0)."""
        if len(self.samples) < 10:
            return 0.0
        now = time.time()
        cutoff = now - self.window_seconds
        recent = [(t, c) for t, c in self.samples if t > cutoff]
        if not recent:
            return 0.0
        return sum(c for _, c in recent) / len(recent)

    def set_threshold(self, threshold):
        self.threshold = threshold
