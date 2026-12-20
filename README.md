# Real-Time Gesture-Controlled Digital Twin of an Industrial Robot

A Python-based digital twin that lets you control a simulated **KUKA KR5 sixx R650WP** industrial robotic arm in real time using hand gestures captured from a webcam — no physical controller needed.

## Overview

This project combines computer-vision-based hand tracking with a physics-accurate robot simulation to create an intuitive, contactless way to control an industrial manipulator. Show your hand to the webcam, and the position of your index fingertip drives the end-effector of the simulated robot in the PyBullet physics environment.

## Features

- **Real-time hand tracking** using a lightweight on-device gesture recognition model (TFLite / MediaPipe-based `hand_landmarker.task`)
- **Physics-based simulation** of the robot and its environment via [PyBullet](https://pybullet.org/)
- **Accurate robot model** — imports the KR5 sixx R650WP URDF description, including full mesh geometry (STL) for each link
- **Live inverse kinematics** mapping the tracked fingertip position to the robot's end-effector

## Tech Stack

- Python
- [PyBullet](https://pybullet.org/) — physics simulation & rendering
- OpenCV — webcam capture
- MediaPipe / TensorFlow Lite — hand landmark detection
- URDF — robot description format

## Project Structure

```
digital_twin/
├── sim.py                                 # Main simulation & gesture-control loop
├── hand_landmarker.task                   # Pretrained hand landmark detection model
└── KR5sixxR650WP_description-master/      # Robot URDF, meshes, and launch/config files
    ├── robots/
    │   └── kr5sixx_r650wp_description.URDF
    ├── meshes/                            # STL geometry for each robot link
    ├── launch/
    └── package.xml
```

## Getting Started

### Prerequisites

- Python 3.11 (a virtual environment is recommended)
- A webcam

### Installation

```bash
git clone https://github.com/rohanyadav2005/-Real-time-gesture-controlled-digital-twin-of-an-industrial-robot-.git
cd -Real-time-gesture-controlled-digital-twin-of-an-industrial-robot-

python -m venv .venv
.venv\Scripts\Activate.ps1   # Windows PowerShell

pip install pybullet opencv-python mediapipe numpy
```

> If a `requirements.txt` is added later, install with `pip install -r requirements.txt` instead.

### Usage

```bash
python sim.py
```

1. A PyBullet simulation window will open with the KR5 sixx R650WP robot loaded.
2. A webcam feed will start — show your hand to the camera.
3. Move your **index fingertip**; the robot's end-effector will follow its position in real time.
4. Press `Ctrl+C` in the terminal to quit.

## Robot Model

The robot description (`KR5sixxR650WP_description-master`) is a URDF/ROS package for the KUKA KR5 sixx R650WP, used here purely for its kinematic and visual mesh data within the PyBullet simulation.

## Roadmap / Ideas

- [ ] Add support for multiple gesture types (e.g. gripper open/close via pinch)
- [ ] Add a `requirements.txt`
- [ ] Record and replay gesture trajectories
- [ ] Collision detection with simulated obstacles


## Author

**Rohan Yadav**
[LinkedIn](https://www.linkedin.com/in/rohanyadav013)
