import pybullet as p
import pybullet_data
import time
import os
import cv2
import mediapipe as mp
import threading
import numpy as np

# ── Shared state ──────────────────────────────────────────
hand_target = [0.3, 0.0, 0.4]  # [x, y, z] updated by camera thread
lock = threading.Lock()

# ── Camera + MediaPipe thread ─────────────────────────────
def hand_tracking_thread():
    from cvzone.HandTrackingModule import HandDetector

    cap = cv2.VideoCapture(0)
    detector = HandDetector(maxHands=1, detectionCon=0.7)

    while True:
        ret, frame = cap.read()
        if not ret:
            continue

        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape

        hands, frame = detector.findHands(frame, draw=True)

        if hands:
            lm = hands[0]["lmList"]  # 21 landmarks, each [x, y, z]
            tip = lm[8]              # index finger tip

            # Normalize to 0-1
            nx = tip[0] / w
            ny = tip[1] / h

            # Map to robot workspace
            rx =  0.4
            ry = -(nx - 0.5) * 1.2
            rz =  0.7 - ny * 0.6

            with lock:
                hand_target[0] = rx
                hand_target[1] = ry
                hand_target[2] = max(0.05, rz)

            cv2.putText(frame, f"Robot: ({ry:.2f}, {rz:.2f})",
                        (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)

        cv2.imshow("Hand Tracking", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

# ── Start camera thread ───────────────────────────────────
t = threading.Thread(target=hand_tracking_thread, daemon=True)
t.start()

# ── PyBullet setup ────────────────────────────────────────
BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
data_path = pybullet_data.getDataPath()

physicsClient = p.connect(p.GUI)
p.setAdditionalSearchPath(data_path)
p.setAdditionalSearchPath(os.path.join(BASE_DIR, "KR5sixxR650WP_description-master", "meshes"))
p.setAdditionalSearchPath(os.path.join(BASE_DIR, "KR5sixxR650WP_description-master", "robots"))

p.setGravity(0, 0, -9.8)
p.loadURDF(os.path.join(data_path, "plane.urdf"))

urdf_path = os.path.join(BASE_DIR, "KR5sixxR650WP_description-master",
                         "robots", "kr5sixx_r650wp_description.URDF")
robotId = p.loadURDF(urdf_path, [0, 0, 0], useFixedBase=True)

num_joints       = p.getNumJoints(robotId)
end_effector_idx = num_joints - 1
print(f"Joints: {num_joints}, End-effector: {end_effector_idx}")

# Red target sphere
vis  = p.createVisualShape(p.GEOM_SPHERE, rgbaColor=[1, 0, 0, 1], radius=0.05)
targetId = p.createMultiBody(baseMass=0, baseVisualShapeIndex=vis,
                              basePosition=hand_target)

# Camera view — side angle to see the arm nicely
p.resetDebugVisualizerCamera(cameraDistance=2.0,
                              cameraYaw=45,
                              cameraPitch=-30,
                              cameraTargetPosition=[0, 0, 0.5])

print("Show your hand to the webcam — index finger tip controls the robot!")
print("Press Ctrl+C to quit.")

# ── Simulation loop ───────────────────────────────────────
try:
    while True:
        with lock:
            target = list(hand_target)

        # Move red sphere to target
        p.resetBasePositionAndOrientation(targetId, target, [0, 0, 0, 1])

        # IK → joint angles
        joint_angles = p.calculateInverseKinematics(robotId, end_effector_idx, target)

        for i in range(num_joints):
            p.setJointMotorControl2(bodyIndex=robotId,
                                    jointIndex=i,
                                    controlMode=p.POSITION_CONTROL,
                                    targetPosition=joint_angles[i],
                                    force=500)

        p.stepSimulation()
        time.sleep(1./240.)

except KeyboardInterrupt:
    p.disconnect()
    print("Simulation closed.")