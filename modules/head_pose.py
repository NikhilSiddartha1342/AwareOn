"""Head pose estimation for distraction detection."""
import cv2
import numpy as np


class HeadPoseEstimator:
    """Estimates head orientation using facial landmarks and solvePnP."""

    # 3D model points (generic face model)
    MODEL_POINTS = np.array([
        (0.0, 0.0, 0.0),          # Nose tip
        (0.0, -330.0, -65.0),     # Chin
        (-225.0, 170.0, -135.0),  # Left eye corner
        (225.0, 170.0, -135.0),   # Right eye corner
        (-150.0, -150.0, -125.0), # Left mouth corner
        (150.0, -150.0, -125.0),  # Right mouth corner
    ], dtype=np.float64)

    # MediaPipe FaceMesh indices for the 6 points above
    LANDMARK_IDS = [1, 152, 263, 33, 287, 57]

    def __init__(self, yaw_threshold=30, pitch_threshold=25, distraction_frames=15):
        self.yaw_threshold = yaw_threshold
        self.pitch_threshold = pitch_threshold
        self.distraction_frames = distraction_frames
        self.distraction_counter = 0
        self.is_distracted = False
        self.current_yaw = 0.0
        self.current_pitch = 0.0
        self.current_roll = 0.0

    def estimate(self, landmarks, frame_shape):
        """Estimate head pose from landmarks. Returns (yaw, pitch, roll) in degrees."""
        h, w = frame_shape[:2]

        image_points = np.array([
            landmarks[idx][:2] for idx in self.LANDMARK_IDS
        ], dtype=np.float64)

        focal_length = w
        center = (w / 2, h / 2)
        camera_matrix = np.array([
            [focal_length, 0, center[0]],
            [0, focal_length, center[1]],
            [0, 0, 1],
        ], dtype=np.float64)
        dist_coeffs = np.zeros((4, 1))

        success, rotation_vec, translation_vec = cv2.solvePnP(
            self.MODEL_POINTS, image_points, camera_matrix, dist_coeffs,
            flags=cv2.SOLVEPNP_ITERATIVE,
        )

        if not success:
            return None

        rotation_mat, _ = cv2.Rodrigues(rotation_vec)
        pose_mat = cv2.hconcat([rotation_mat, translation_vec])
        _, _, _, _, _, _, euler_angles = cv2.decomposeProjectionMatrix(
            cv2.hconcat([rotation_mat, translation_vec.reshape(3, 1)])
        )

        pitch = euler_angles[0][0]
        yaw = euler_angles[1][0]
        roll = euler_angles[2][0]

        self.current_yaw = yaw
        self.current_pitch = pitch
        self.current_roll = roll

        return yaw, pitch, roll

    def check_distraction(self, yaw, pitch):
        """Check if driver is distracted based on head pose."""
        looking_away = abs(yaw) > self.yaw_threshold or pitch < -self.pitch_threshold

        if looking_away:
            self.distraction_counter += 1
        else:
            self.distraction_counter = max(0, self.distraction_counter - 1)

        self.is_distracted = self.distraction_counter >= self.distraction_frames

        direction = "CENTER"
        if yaw < -self.yaw_threshold:
            direction = "LEFT"
        elif yaw > self.yaw_threshold:
            direction = "RIGHT"
        if pitch < -self.pitch_threshold:
            direction = "DOWN"

        return self.is_distracted, direction
