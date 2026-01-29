import tkinter as tk
import customtkinter as ctk
from PIL import Image, ImageTk
import cv2
import time
from core.camera import Camera
from core.face_auth import FaceAuthenticator
from core.liveness import LivenessDetector
from database.db import get_all_users, log_attendance

class AttendancePage(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        self.camera = None
        self.face_auth = FaceAuthenticator()
        self.liveness_detector = LivenessDetector()
        self.is_running = False
        
        self.known_users = [] # List of (id, name, blob)
        self.current_user_id = None
        self.last_attendance_time = 0
        
        # UI
        self.label = ctk.CTkLabel(self, text="Attendance System", font=ctk.CTkFont(size=24, weight="bold"))
        self.label.pack(pady=10)
        
        self.msg_label = ctk.CTkLabel(self, text="Initializing...", font=ctk.CTkFont(size=18))
        self.msg_label.pack(pady=5)

        self.video_label = ctk.CTkLabel(self, text="")
        self.video_label.pack(pady=10)

    def on_show(self):
        self.is_running = True
        self.known_users = get_all_users() # Refresh user list
        self.liveness_detector.reset()
        self.current_user_id = None
        self.msg_label.configure(text="Looking for faces...", text_color="white")
        
        # Ensure model is trained if file exists or users exist
        if self.known_users and not list(self.face_auth.label_map.keys()) and not self.face_auth.train_model(self.known_users):
             pass # Train model triggered inside train_model

        try:
            self.camera = Camera()
            self.update_loop()
        except ValueError:
            self.msg_label.configure(text="Error: Camera not found!", text_color="red")

    def on_hide(self):
        self.is_running = False
        if self.camera:
            del self.camera
            self.camera = None

    def update_loop(self):
        if not self.is_running or not self.camera:
            return
            
        ret, frame = self.camera.get_frame()
        if ret:
            # 1. Liveness (Full Frame Analysis)
            # We process liveness first or parallel. 
            # In this refactor, liveness_detector.process_frame returns bool immediately if blink sequence finished.
            is_blinked = self.liveness_detector.process_frame(frame)
            
            # 2. Detect Face
            locations, _ = self.face_auth.detect_face(frame)
            
            cv2_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            if locations:
                top, right, bottom, left = locations[0]
                color = (255, 0, 0) # Red
                
                # 3. Recognize
                user_id, name = self.face_auth.recognize_user(frame, locations[0], self.known_users)
                
                status_text = "Who are you?"
                
                if user_id:
                    name_text = f"User: {name}"
                    # Prompts
                    if is_blinked:
                        # Success!
                        color = (0, 255, 0) # Green
                        status_text = f"VERIFIED: {name}"
                        
                        if time.time() - self.last_attendance_time > 5:
                            log_attendance(user_id, "PUNCH_IN")
                            self.last_attendance_time = time.time()
                            self.msg_label.configure(text=f"SUCCESS: {name} Marked Present!", text_color="#00FF00")
                    else:
                        color = (0, 100, 255) # Orange/Blue
                        status_text = f"Hi {name}. Please BLINK."
                        self.msg_label.configure(text=f"Hi {name}! Please BLINK to verify.", text_color="yellow")

                    cv2.putText(cv2_image, name_text, (left, top - 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
                else:
                    self.msg_label.configure(text="Unknown Face", text_color="red")

                cv2.rectangle(cv2_image, (left, top), (right, bottom), color, 2)
                cv2.putText(cv2_image, status_text, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            
            else:
                self.msg_label.configure(text="Looking for faces...", text_color="white")

            # Update UI
            img = Image.fromarray(cv2_image)
            img_tk = ctk.CTkImage(light_image=img, dark_image=img, size=(640, 480))
            self.video_label.configure(image=img_tk)
            self.video_label.image = img_tk

        self.after(30, self.update_loop)
