import cv2
from ultralytics import YOLO
import os
import argparse
from datetime import datetime
from src.notifications.firebase_notifier import FirebaseNotifier

MODEL_PATH = "runs/train/vigilant_exp/weights/best.pt"   

CONF_THRESHOLD = 0.55
IOU_THRESHOLD = 0.45

DEFAULT_SOURCE = 0  
FIREBASE_CRED_PATH = "firebase-service-account.json"   
FIREBASE_TOPIC = "fire_alerts"                         

SAVE_LOCAL_ALERTS = True
ALERT_FOLDER = "alerts"

os.makedirs(ALERT_FOLDER, exist_ok=True)

model = YOLO(MODEL_PATH)
try:
    notifier = FirebaseNotifier(cred_path=FIREBASE_CRED_PATH)
except Exception as e:
    print(f"Firebase init failed (notifications will only print): {e}")
    notifier = None

print(f"   Model      : {MODEL_PATH}")
print(f"   Source     : {'Webcam' if DEFAULT_SOURCE == 0 else DEFAULT_SOURCE}")
print(f"   Confidence : {CONF_THRESHOLD}")
print(f"   Firebase   : {'Enabled' if notifier else 'Disabled (print only)'}")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=str, default=DEFAULT_SOURCE,
                        help='0 = webcam, rtsp://... or video file path')
    parser.add_argument('--conf', type=float, default=CONF_THRESHOLD)
    args = parser.parse_args()

    source = args.source
    conf = args.conf

    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        print(f"Error: Could not open source {source}")
        return

    print("Camera/Stream opened successfully. Press 'q' to quit.")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Stream ended or camera disconnected")
            break

        results = model(frame, conf=conf, iou=IOU_THRESHOLD, verbose=False)[0]

        fire_detected = False
        max_conf = 0.0

        for box in results.boxes:
            cls_id = int(box.cls[0])
            conf_score = float(box.conf[0])
            label = model.names[cls_id]

            if label in ['fire', 'smoke']:
                fire_detected = True
                if conf_score > max_conf:
                    max_conf = conf_score

                x1, y1, x2, y2 = map(int, box.xyxy[0])
                color = (0, 0, 255) if label == 'fire' else (0, 165, 255)
                
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)
                cv2.putText(frame, f"{label} {conf_score:.2f}", 
                            (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)

        if fire_detected:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            alert_path = f"{ALERT_FOLDER}/alert_{timestamp}.jpg"
            
            if SAVE_LOCAL_ALERTS:
                cv2.imwrite(alert_path, frame)

            if notifier:
                try:
                    image_url = notifier.upload_image(alert_path)
                    notifier.send_push_notification(
                        topic=FIREBASE_TOPIC,
                        title="VIGILANT AI ALERT",
                        body=f"{label.capitalize()} detected with {max_conf:.1%} confidence!",
                        image_url=image_url,
                        confidence=max_conf
                    )
                except Exception as e:
                    print(f"Notification failed: {e}")
            else:
                print(f"FIRE/SMOKE DETECTED! Conf: {max_conf:.2f} | Image: {alert_path}")

        cv2.imshow("Vigilant AI Fire & Smoke Detection", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            print("Quitting...")
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()