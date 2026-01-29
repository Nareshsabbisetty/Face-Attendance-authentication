import tkinter as tk
import customtkinter as ctk
from PIL import Image, ImageTk
import cv2
import numpy as np
from core.camera import Camera
from core.face_auth import FaceAuthenticator
from database.db import register_user, get_all_users

class RegisterPage(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        self.camera = None
        self.face_auth = FaceAuthenticator()
        self.is_running = False
        
        # UI Elements
        self.label = ctk.CTkLabel(self, text="Register New User", font=ctk.CTkFont(size=24, weight="bold"))
        self.label.pack(pady=10)
        
        self.name_entry = ctk.CTkEntry(self, placeholder_text="Enter Full Name")
        self.name_entry.pack(pady=10)
        
        self.video_label = ctk.CTkLabel(self, text="") # Empty text, will hold image
        self.video_label.pack(pady=10)
        
        self.capture_btn = ctk.CTkButton(self, text="Capture & Register", command=self.capture_face)
        self.capture_btn.pack(pady=10)
        
        self.status_label = ctk.CTkLabel(self, text="", text_color="yellow")
        self.status_label.pack(pady=5)

    def on_show(self):
        self.is_running = True
        try:
            self.camera = Camera()
            self.update_video()
        except ValueError:
            self.status_label.configure(text="Error: Camera not found!", text_color="red")

    def on_hide(self):
        self.is_running = False
        if self.camera:
            del self.camera
            self.camera = None

    def update_video(self):
        if not self.is_running or not self.camera:
            return
            
        ret, frame = self.camera.get_frame()
        if ret:
            # Detect face for UI feedback
            locations, _ = self.face_auth.detect_face(frame)
            
            # Draw box
            for (top, right, bottom, left) in locations:
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)

            # Simple convert for display
            cv2_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(cv2_image)
            
            # Resize for UI
            img_tk = ctk.CTkImage(light_image=img, dark_image=img, size=(640, 480))
            
            self.video_label.configure(image=img_tk)
            self.video_label.image = img_tk # Keep reference
        
        self.after(30, self.update_video)

    def capture_face(self):
        name = self.name_entry.get()
        if not name:
            self.status_label.configure(text="Please enter a name first.", text_color="red")
            return
            
        if not self.camera:
            return

        ret, frame = self.camera.get_frame()
        if ret:
            # 1. Detect Face
            locations, _ = self.face_auth.detect_face(frame)
            
            if not locations:
                self.status_label.configure(text="No face detected. Try again.", text_color="red")
                return
                
            if len(locations) > 1:
                self.status_label.configure(text="Multiple faces detected. Ensure only one person.", text_color="red")
                return
                
            # 2. Get Face Image (Gray)
            gray_face = self.face_auth.get_face_image(frame, locations[0])
            
            # Encode to JPG for DB storage
            success, encoded_img = cv2.imencode('.jpg', gray_face)
            if not success:
                self.status_label.configure(text="Error encoding image.", text_color="red")
                return
                
            jpg_bytes = encoded_img.tobytes()
            
            # 3. Save to DB
            try:
                user_id = register_user(name, jpg_bytes)
                self.status_label.configure(text=f"Success! {name} registered (ID: {user_id})", text_color="green")
                self.name_entry.delete(0, "end")
                
                # 4. Retrain Model immediately so they can punch in
                self.status_label.configure(text=f"Training model...", text_color="yellow")
                users = get_all_users()
                self.face_auth.train_model(users)
                self.status_label.configure(text=f"Ready! You can now Punch In.", text_color="green")
                
            except Exception as e:
                self.status_label.configure(text=f"Database Error: {e}", text_color="red")
