# Technical Documentation: Face Authentication System

## 1. Model and Approach

### Face Recognition
The system utilizes the `face_recognition` library, which is built on top of **dlib**'s state-of-the-art face recognition capabilities.
-   **Architecture**: It uses a **ResNet-34** inspired deep learning model.
-   **Metric Learning**: The model is trained using a **Triplet Loss** function. This ensures that:
    -   Images of the same person are mapped close together in 128-dimensional space.
    -   Images of different people are mapped far apart.
-   **Encoding**: Each face is converted into a **128-d vector** (embedding). Authentication is performed by calculating the **Euclidean distance** between the live face embedding and the stored user embeddings.

### Liveness Detection (Anti-Spoofing)
To prevent "presentation attacks" (e.g., holding up a printed photo or phone screen), we implemented a **Challenge-Response** liveness check.
-   **Technique**: Eye Aspect Ratio (EAR) Blink Detection.
-   **Algorithm**:
    1.  Detect facial landmarks (68-point model).
    2.  Calculate the ratio of vertical eye landmark distances to horizontal eye width.
    3.  If the ratio falls below a threshold (0.25) for a set number of frames, it registers as a blink.
-   **Logic**: A static photo cannot blink. The system requires the user to blink while looking at the camera to trigger the "Punch In".

## 2. Accuracy Expectations

-   **Face Recognition**: The dlib model has an accuracy of **99.38%** on the Labeled Faces in the Wild (LFW) benchmark.
-   **False Positive Rate**: Minimal at the current threshold (tolerance=0.5). Tuning this tolerance trades off between strictness (rejecting valid users) and security (accepting lookalikes).
-   **Liveness**: The blink detection is robust against static 2D spoofing but may be tricked by high-quality video playbacks (replay attacks). For this assignment's scope (Basic Attempt), this meets the criteria.

## 3. Known Failure Cases & Limitations

1.  **Lighting**:
    -   **Issue**: Extreme backlighting or very dark environments prevent face detection.
    -   **Mitigation**: The system attempts to equalize histograms (via simple pre-processing in OpenCV) but physical lighting is still key.
2.  **Occlusions**:
    -   **Issue**: Heavy sunglasses or masks covering the nose/mouth will fail landmark detection, breaking both recognition and liveness.
3.  **Head Pose**:
    -   **Issue**: Profiles (side views) or extreme angles (> 45 degrees) may not generate a valid encoding.
4.  **Hardware Lag**:
    -   **Issue**: On older CPUs, the frame rate may drop during encoding, making the "blink" detection feel sluggish.
    -   **Mitigation**: We resize frames to 1/4th resolution before processing to maintain real-time performance.

## 4. Training Process
Since we use a pre-trained model (dlib's `dlib_face_recognition_resnet_model_v1.dat`), there is no "training" phase required by the end-user.
-   **Registration Phase**: Acts as "One-Shot Learning". We take a single reference image (the registration capture), encode it, and use it as the ground truth.
