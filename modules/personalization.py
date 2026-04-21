"""Driver personalization and calibration system."""
import json
import os
import time
import numpy as np


class PersonalizationManager:
    """Manages per-user calibration and adaptive thresholds."""

    def __init__(self, profiles_dir="profiles"):
        self.profiles_dir = profiles_dir
        os.makedirs(profiles_dir, exist_ok=True)
        self.current_profile = None
        self.calibration_data = {"ear": [], "mar": []}

    def start_calibration(self, duration_seconds=10):
        """Initialize calibration phase."""
        self.calibration_data = {"ear": [], "mar": []}
        self.calibration_start = time.time()
        self.calibration_duration = duration_seconds
        print(f"[Calibration] Starting {duration_seconds}s calibration. Look straight ahead and stay relaxed.")

    def add_calibration_sample(self, ear, mar):
        """Add a sample during calibration."""
        self.calibration_data["ear"].append(ear)
        self.calibration_data["mar"].append(mar)

    def is_calibrating(self):
        """Check if calibration is still in progress."""
        if not hasattr(self, "calibration_start"):
            return False
        return (time.time() - self.calibration_start) < self.calibration_duration

    def finish_calibration(self, user_id="default"):
        """Finish calibration and save profile."""
        if not self.calibration_data["ear"]:
            print("[Calibration] No data collected!")
            return None

        ear_values = np.array(self.calibration_data["ear"])
        mar_values = np.array(self.calibration_data["mar"])

        profile = {
            "user_id": user_id,
            "ear_baseline": float(np.mean(ear_values)),
            "ear_std": float(np.std(ear_values)),
            "ear_threshold": float(np.mean(ear_values) - 1.5 * np.std(ear_values)),
            "mar_baseline": float(np.mean(mar_values)),
            "mar_std": float(np.std(mar_values)),
            "mar_threshold": float(np.mean(mar_values) + 2.0 * np.std(mar_values)),
            "samples_collected": len(ear_values),
            "calibrated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        }

        path = os.path.join(self.profiles_dir, f"{user_id}.json")
        with open(path, "w") as f:
            json.dump(profile, f, indent=2)

        self.current_profile = profile
        print(f"[Calibration] Profile saved: EAR threshold={profile['ear_threshold']:.3f}, MAR threshold={profile['mar_threshold']:.3f}")
        return profile

    def load_profile(self, user_id="default"):
        """Load an existing user profile."""
        path = os.path.join(self.profiles_dir, f"{user_id}.json")
        if os.path.exists(path):
            with open(path) as f:
                self.current_profile = json.load(f)
            print(f"[Personalization] Loaded profile for '{user_id}'")
            return self.current_profile
        return None

    def get_thresholds(self):
        """Get personalized thresholds or defaults."""
        if self.current_profile:
            return {
                "ear_threshold": self.current_profile["ear_threshold"],
                "mar_threshold": self.current_profile["mar_threshold"],
            }
        return {"ear_threshold": 0.21, "mar_threshold": 0.6}
