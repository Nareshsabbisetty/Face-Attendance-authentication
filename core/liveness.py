import mediapipe as mp
import cv2
from scipy.spatial import distance as dist

class LivenessDetector:
    def __init__(self):
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        # Constants for blink
        self.EAR_THRESHOLD = 0.25 # Slightly different for MP landmarks
        self.CONSECUTIVE_FRAMES = 2
        
        self.counter = 0
        self.blinked = False
        
        # Landmark indices for MediaPipe (Mesh)
        # Left eye: [33, 160, 158, 133, 153, 144] (approx)
        # Right eye: [362, 385, 387, 263, 373, 380] (approx)
        self.LEFT_EYE = [33, 160, 158, 133, 153, 144]
        self.RIGHT_EYE = [362, 385, 387, 263, 373, 380]


    def eye_aspect_ratio(self, landmarks, indices):
        # specific to MediaPipe 3D normalized coords
        # we need to convert to 2D for EAR
        
        # Points
        # P1, P2, P3, P4, P5, P6
        # Vertical: P2-P6, P3-P5
        # Horizontal: P1-P4
        
        p = [landmarks[i] for i in indices]
        
        # Vertical
        A = dist.euclidean((p[1].x, p[1].y), (p[5].x, p[5].y))
        B = dist.euclidean((p[2].x, p[2].y), (p[4].x, p[4].y))
        
        # Horizontal
        C = dist.euclidean((p[0].x, p[0].y), (p[3].x, p[3].y))
        
        if C == 0: return 0
        ear = (A + B) / (2.0 * C)
        return ear

    def process_frame(self, frame):
        """
        Process frame to find landmarks. 
        Returns (is_live, landmarks_drawn_frame)
        """
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(frame_rgb)
        
        if results.multi_face_landmarks:
            for face_landmarks in results.multi_face_landmarks:
                # Check Blink
                leftEAR = self.eye_aspect_ratio(face_landmarks.landmark, self.LEFT_EYE)
                rightEAR = self.eye_aspect_ratio(face_landmarks.landmark, self.RIGHT_EYE)
                
                ear = (leftEAR + rightEAR) / 2.0
                
                if ear < self.EAR_THRESHOLD:
                    self.counter += 1
                else:
                    if self.counter >= self.CONSECUTIVE_FRAMES:
                        self.blinked = True
                    self.counter = 0
            return self.blinked
        
        return False

    def reset(self):
        self.counter = 0
        self.blinked = False
