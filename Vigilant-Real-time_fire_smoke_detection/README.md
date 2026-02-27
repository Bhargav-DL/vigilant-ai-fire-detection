# Vigilant AI – Real-time Fire & Smoke Detection System

**Early-stage fire & smoke detection** with instant mobile notifications  
Production-ready computer vision solution running on **edge** (NVIDIA Jetson Orin Nano) + **cloud** (Firebase)

https://github.com/Bhargav-DL/vigilant-ai-fire-detection

## Features

- Real-time object detection using **YOLOv8**
- Classes: **fire** & **smoke**
- Very early ignition-stage detection
- Instant push notifications + captured image to mobile app via **Firebase Cloud Messaging**
- Images automatically uploaded to **Firebase Storage**
- Edge deployment optimized with **TensorRT** (.engine format)
- Hybrid architecture: **Jetson Orin Nano** (inference) + **Firebase** (alert delivery)
- Local saving of alert images (optional)
- Configurable confidence threshold, RTSP / webcam / video file input