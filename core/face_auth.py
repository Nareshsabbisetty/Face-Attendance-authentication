import cv2
import numpy as np
import mediapipe as mp
import os
import pickle

class FaceAuthenticator:
    def __init__(self):
        # MediaPipe Face Detection
        self.mp_face_detection = mp.solutions.face_detection
        self.face_detection = self.mp_face_detection.FaceDetection(model_selection=0, min_detection_confidence=0.6)
        
        # OpenCV LBPH Recognizer
        self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        self.model_path = "trainer.yml"
        self.label_map = {} # Maps internal ID to User ID
        
        if os.path.exists(self.model_path):
            self.recognizer.read(self.model_path)
            # We also need to save/load the label map somehow. 
            # For simplicity, we will retrain on startup or assume the DB is truth.
            # In a real app, strict mapping is needed. 
            # Here, we'll try to rely on the recognized ID being the UserID.

    def detect_face(self, frame):
        """
        Detects face using MediaPipe.
        Returns locations [top, right, bottom, left] and the frame.
        """
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_detection.process(frame_rgb)
        
        locations = []
        if results.detections:
            h, w, _ = frame.shape
            for detection in results.detections:
                bboxC = detection.location_data.relative_bounding_box
                left = int(bboxC.xmin * w)
                top = int(bboxC.ymin * h)
                width_b = int(bboxC.width * w)
                height_b = int(bboxC.height * h)
                
                # Fix out of bounds
                left = max(0, left)
                top = max(0, top)
                right = min(w, left + width_b)
                bottom = min(h, top + height_b)
                
                locations.append((top, right, bottom, left))
                
        return locations, frame

    def get_face_image(self, frame, location):
        """
        Crops and converts face to grayscale for LBPH.
        """
        top, right, bottom, left = location
        face_img = frame[top:bottom, left:right]
        gray = cv2.cvtColor(face_img, cv2.COLOR_BGR2GRAY)
        return gray

    def train_model(self, users):
        """
        Retrains the LBPH model with all registered users.
        users: list of tuples (id, name, face_encoding_blob) 
        Note: logic changes here. face_encoding_blob is now a pickled list of face images? 
        OR we save the images to disk.
        
        For this refactor, we will stash the *raw image* (or grayscale bytes) in the DB blob 
        instead of the dlib encoding.
        """
        faces = []
        ids = []
        
        for u_id, name, blob in users:
            try:
                # Expecting blob to be an encoded jpg or raw bytes of the grayscale face
                # Let's assume we store the numpy array as bytes
                # But LBPH needs multiple images for better accuracy.
                # One-shot training with LBPH is weak, but workable for assignment.
                
                # decoding the blob back to image
                nparr = np.frombuffer(blob, np.uint8)
                img = cv2.imdecode(nparr, cv2.IMREAD_GRAYSCALE)
                
                if img is None:
                    continue
                    
                faces.append(img)
                ids.append(u_id)
            except Exception as e:
                print(f"Error loading training data for {name}: {e}")
                
        if faces:
            self.recognizer.train(faces, np.array(ids))
            self.recognizer.save(self.model_path)
            print("Model trained.")

    def recognize_user(self, frame, location_tuple, known_users=None):
        """
        Returns (user_id, name)
        """
        # If no model, can't recognize
        if not os.path.exists(self.model_path):
            return None, None
            
        gray_face = self.get_face_image(frame, location_tuple)
        
        try:
            # predict returns (id, confidence)
            # confidence: 0 is perfect match. 
            id_, conf = self.recognizer.predict(gray_face)
            
            # Confidence threshold: < 100 is usually good for LBPH. < 50 is strong.
            if conf < 80:
                # Find name
                name = "Unknown"
                for u_id, u_name, _ in known_users:
                    if u_id == id_:
                        name = u_name
                        break
                return id_, name
            else:
                return None, None
        except Exception as e:
            # Model might not be trained
            return None, None

    def get_landmarks(self, frame):
        # Implemented in LivenessDetector now
        pass
