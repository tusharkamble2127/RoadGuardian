# 🚗 RoadGuardian: Intelligent Driver Monitoring and Accident Detection System

## 📌 Project Overview

**RoadGuardian** is an intelligent driver safety system designed to improve road safety by monitoring driver behavior, detecting signs of fatigue, and identifying potential road accidents.

The project aims to integrate computer vision and hardware-based sensor technologies to provide real-time driver monitoring, safety alerts, and emergency response support.

RoadGuardian consists of two major modules:

1. **Driver Drowsiness Detection Module** – Detects signs of driver fatigue and alerts the driver to prevent accidents.
2. **Accident Detection Module** – Aims to detect vehicle accidents using sensors and trigger emergency alerts.

Currently, the Driver Drowsiness Detection Module has been implemented. The Accident Detection Module is planned for future development.

---

## 🎯 Project Objectives

- Monitor driver alertness in real time.
- Detect signs of drowsiness using computer vision.
- Generate alerts when drowsiness is detected.
- Develop a sensor-based accident detection system.
- Improve road safety through automated monitoring and emergency notifications.

---

## 🧩 Project Modules

### 1. Driver Drowsiness Detection Module

**Status: Implemented**

This module uses computer vision to monitor the driver's facial features and detect signs of drowsiness in real time.

It uses OpenCV and MediaPipe Face Mesh to identify facial landmarks and calculate the Eye Aspect Ratio (EAR). When the driver's eyes remain closed beyond a defined threshold, the system identifies a possible drowsiness condition and triggers an alert.

**Key Features:**
- Real-time face and eye monitoring.
- Facial landmark detection using MediaPipe.
- Eye Aspect Ratio (EAR) calculation.
- Detection of prolonged eye closure.
- Drowsiness alerts to warn the driver.
- Telegram Bot API integration for notifications.

**Technologies Used:**
- Python
- OpenCV
- MediaPipe
- Arduino (optional hardware integration)
- Telegram Bot API

### 2. Accident Detection Module

**Status: Planned – Future Development**

This module will focus on detecting potential vehicle accidents using hardware sensors and automatically initiating emergency notifications.

The planned implementation will use an ESP32 microcontroller and an MPU6050 accelerometer and gyroscope sensor to monitor sudden changes in vehicle motion, impact, and abnormal movement patterns.

**Planned Features:**
- Real-time vehicle motion monitoring.
- Detection of sudden impact and abnormal acceleration.
- GPS-based vehicle location tracking.
- Emergency SMS notifications.
- Buzzer-based alert mechanism.
- Integration with a cloud platform for monitoring and data storage.

**Planned Technologies:**
- ESP32
- MPU6050 Accelerometer and Gyroscope
- GPS Module (NEO-6M)
- GSM Module (SIM800L)
- Firebase
- Embedded C / Arduino IDE

*Note: The Accident Detection Module has not been implemented yet and is part of the future development plan.*

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Computer Vision | OpenCV |
| Facial Landmark Detection | MediaPipe |
| Notifications | Telegram Bot API |
| Microcontroller | Arduino / ESP32 |
| Motion Sensor (Planned) | MPU6050 |
| GPS (Planned) | NEO-6M |
| GSM (Planned) | SIM800L |
| Cloud Platform (Planned) | Firebase |

---

## 📊 Project Development Status

| Module | Status |
|---|---|
| Driver Drowsiness Detection | ✅ Implemented |
| Accident Detection | ⏳ Planned |
| Hardware Integration for Accident Detection | ⏳ Planned |
| Complete System Integration | ⏳ Planned |

---

## 🚀 Future Enhancements

- Complete the Accident Detection Module.
- Integrate ESP32 with motion and impact sensors.
- Implement GPS-based accident location tracking.
- Add GSM-based emergency SMS notifications.
- Integrate both modules into a unified driver safety system.
- Develop a centralized dashboard for monitoring driver safety and accident alerts.

---

## 💡 Expected Outcome

The final goal of RoadGuardian is to develop an intelligent driver safety system that combines real-time drowsiness monitoring with automatic accident detection.

By integrating computer vision, embedded systems, and communication technologies, the project aims to help reduce road accidents and improve emergency response.

---

## 👨‍💻 Project Development

**Project Name:** RoadGuardian – Intelligent Driver Monitoring and Accident Detection System

**Current Development:** Driver Drowsiness Detection Module implemented; Accident Detection Module planned for future development.

---

*RoadGuardian – Towards Safer Roads Through Intelligent Technology.*