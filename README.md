# Face Authentication Attendance System

A python-based desktop application for Face Authentication and Attendance with Liveness Detection.

## Features
- **Face Registration**: Capture and save user face encodings.
- **Real-time Attendance**: Recognize users and mark attendance.
- **Liveness Detection**: Requires the user to **BLINK** to verify they are real (anti-spoofing).
- **Admin Panel**: View attendance logs.

## Prerequisites
- Python 3.8+
- Webcam

## Installation

1.  **Install CMake** (Required for dlib):
    -   Download specific for Windows if needed, or ensure you have Visual Studio C++ build tools.
    
2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
    *Note: If `dlib` fails to install, try installing the pre-built wheel or install "Desktop development with C++" via Visual Studio Installer.*

## Running the App

Double click `run.bat` or execute:
```bash
python main.py
```

## How to use
1.  Go to **Register User**.
2.  Enter name and look at the camera.
3.  Click **Capture**.
4.  Go to **Attendance**.
5.  Look at the camera. The system will recognize you.
6.  **Blink** when prompted to Punch In.
