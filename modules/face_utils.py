# """Face utility functions using MediaPipe FaceMesh."""
# import cv2
# import numpy as np
# import mediapipe as mp


# class FaceUtils:
#     """Manages MediaPipe FaceMesh and landmark extraction."""

#     # MediaPipe FaceMesh landmark indices for eyes and mouth
#     LEFT_EYE = [362, 385, 387, 263, 373, 380]
#     RIGHT_EYE = [33, 160, 158, 133, 153, 144]
#     UPPER_LIP = [13, 311, 312, 310, 415, 308, 324, 318, 402, 317, 14, 87, 178, 88, 95, 78, 191, 80, 81, 82]
#     LOWER_LIP = [14, 317, 402, 318, 324, 308, 415, 310, 312, 311, 13, 82, 81, 80, 191, 78, 95, 88, 178, 87]
#     MOUTH_OUTER = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185]
#     MOUTH_INNER_TOP = [13]
#     MOUTH_INNER_BOTTOM = [14]
#     MOUTH_LEFT = [78]
#     MOUTH_RIGHT = [308]

#     def __init__(self, max_faces=1, min_detection_confidence=0.5, min_tracking_confidence=0.5):
#         self.mp_face_mesh = mp.solutions.face_mesh
#         self.face_mesh = self.mp_face_mesh.FaceMesh(
#             max_num_faces=max_faces,
#             refine_landmarks=True,
#             min_detection_confidence=min_detection_confidence,
#             min_tracking_confidence=min_tracking_confidence,
#         )
#         self.mp_drawing = mp.solutions.drawing_utils
#         self.mp_drawing_styles = mp.solutions.drawing_styles

#     def process_frame(self, frame):
#         """Process a BGR frame and return face landmarks."""
#         rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#         rgb.flags.writeable = False
#         results = self.face_mesh.process(rgb)
#         return results

#     def get_landmarks(self, results, frame_shape):
#         """Extract landmark coordinates as numpy array (468x3)."""
#         if not results.multi_face_landmarks:
#             return None
#         landmarks = results.multi_face_landmarks[0]
#         h, w = frame_shape[:2]
#         coords = np.array([(lm.x * w, lm.y * h, lm.z * w) for lm in landmarks.landmark])
#         return coords

#     @staticmethod
#     def compute_ear(eye_points):
#         """Compute Eye Aspect Ratio for a set of 6 eye landmarks."""
#         A = np.linalg.norm(eye_points[1] - eye_points[5])
#         B = np.linalg.norm(eye_points[2] - eye_points[4])
#         C = np.linalg.norm(eye_points[0] - eye_points[3])
#         ear = (A + B) / (2.0 * C + 1e-6)
#         return ear

#     @staticmethod
#     def compute_mar(top, bottom, left, right):
#         """Compute Mouth Aspect Ratio."""
#         vertical = np.linalg.norm(top - bottom)
#         horizontal = np.linalg.norm(left - right)
#         mar = vertical / (horizontal + 1e-6)
#         return mar

#     def draw_landmarks(self, frame, results):
#         """Draw face mesh on frame."""
#         if results.multi_face_landmarks:
#             for face_landmarks in results.multi_face_landmarks:
#                 self.mp_drawing.draw_landmarks(
#                     image=frame,
#                     landmark_list=face_landmarks,
#                     connections=self.mp_face_mesh.FACEMESH_TESSELATION,
#                     landmark_drawing_spec=None,
#                     connection_drawing_spec=self.mp_drawing_styles.get_default_face_mesh_tesselation_style(),
#                 )

#     def release(self):
#         self.face_mesh.close()


"""Face utility functions using MediaPipe FaceMesh.

Updated for MediaPipe 0.10.30+ which removed the legacy mp.solutions API.
Uses the new mediapipe.tasks based API with FaceLandmarker.
"""
import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision
from mediapipe.tasks.python.vision import FaceLandmarker, FaceLandmarkerOptions, RunningMode
import urllib.request
import os


# Path where the model will be downloaded/cached
_MODEL_PATH = os.path.join(os.path.dirname(__file__), "face_landmarker.task")
_MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/face_landmarker/"
    "face_landmarker/float16/1/face_landmarker.task"
)


def _ensure_model():
    """Download the FaceLandmarker model if not already present."""
    if not os.path.exists(_MODEL_PATH):
        print("[FaceUtils] Downloading MediaPipe FaceLandmarker model (~30 MB)...")
        urllib.request.urlretrieve(_MODEL_URL, _MODEL_PATH)
        print("[FaceUtils] Model downloaded successfully.")


class FaceUtils:
    """Manages MediaPipe FaceLandmarker and landmark extraction.

    Compatible with MediaPipe 0.10.30+.
    """

    # MediaPipe FaceMesh landmark indices for eyes and mouth
    LEFT_EYE = [362, 385, 387, 263, 373, 380]
    RIGHT_EYE = [33, 160, 158, 133, 153, 144]
    UPPER_LIP = [13, 311, 312, 310, 415, 308, 324, 318, 402, 317, 14, 87, 178, 88, 95, 78, 191, 80, 81, 82]
    LOWER_LIP = [14, 317, 402, 318, 324, 308, 415, 310, 312, 311, 13, 82, 81, 80, 191, 78, 95, 88, 178, 87]
    MOUTH_OUTER = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185]
    MOUTH_INNER_TOP = [13]
    MOUTH_INNER_BOTTOM = [14]
    MOUTH_LEFT = [78]
    MOUTH_RIGHT = [308]

    def __init__(self, max_faces=1, min_detection_confidence=0.5, min_tracking_confidence=0.5):
        _ensure_model()

        options = FaceLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=_MODEL_PATH),
            running_mode=RunningMode.VIDEO,
            num_faces=max_faces,
            min_face_detection_confidence=min_detection_confidence,
            min_face_presence_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
            output_face_blendshapes=False,
            output_facial_transformation_matrixes=False,
        )
        self._landmarker = FaceLandmarker.create_from_options(options)
        self._frame_timestamp_ms = 0

    def process_frame(self, frame):
        """Process a BGR frame and return a results-like object.

        Returns an object with .multi_face_landmarks compatible with existing
        code that reads results.multi_face_landmarks.
        """
        self._frame_timestamp_ms += 33  # ~30 fps assumed

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

        detection = self._landmarker.detect_for_video(mp_image, self._frame_timestamp_ms)

        # Wrap result in a shim so the rest of the codebase keeps working
        return _ResultsShim(detection)

    def get_landmarks(self, results, frame_shape):
        """Extract landmark coordinates as numpy array (478x3)."""
        if not results.multi_face_landmarks:
            return None
        landmarks = results.multi_face_landmarks[0]
        h, w = frame_shape[:2]
        coords = np.array([(lm.x * w, lm.y * h, lm.z * w) for lm in landmarks.landmark])
        return coords

    @staticmethod
    def compute_ear(eye_points):
        """Compute Eye Aspect Ratio for a set of 6 eye landmarks."""
        A = np.linalg.norm(eye_points[1] - eye_points[5])
        B = np.linalg.norm(eye_points[2] - eye_points[4])
        C = np.linalg.norm(eye_points[0] - eye_points[3])
        ear = (A + B) / (2.0 * C + 1e-6)
        return ear

    @staticmethod
    def compute_mar(top, bottom, left, right):
        """Compute Mouth Aspect Ratio."""
        vertical = np.linalg.norm(top - bottom)
        horizontal = np.linalg.norm(left - right)
        mar = vertical / (horizontal + 1e-6)
        return mar

    def draw_landmarks(self, frame, results):
        """Draw face landmarks on frame."""
        if not results.multi_face_landmarks:
            return
        h, w = frame.shape[:2]
        for face_landmarks in results.multi_face_landmarks:
            for lm in face_landmarks.landmark:
                x = int(lm.x * w)
                y = int(lm.y * h)
                cv2.circle(frame, (x, y), 1, (0, 255, 0), -1)

    def release(self):
        """Release resources."""
        self._landmarker.close()


# ---------------------------------------------------------------------------
# Compatibility shim — makes new API look like old mp.solutions results
# ---------------------------------------------------------------------------

class _LandmarkPoint:
    __slots__ = ("x", "y", "z")
    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z


class _FaceLandmarks:
    def __init__(self, landmark_list):
        self.landmark = [_LandmarkPoint(lm.x, lm.y, lm.z) for lm in landmark_list]


class _ResultsShim:
    def __init__(self, detection_result):
        if detection_result.face_landmarks:
            self.multi_face_landmarks = [_FaceLandmarks(face) for face in detection_result.face_landmarks]
        else:
            self.multi_face_landmarks = []
