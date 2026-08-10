from flask import Flask
from flask_socketio import SocketIO, emit
import base64
import cv2
import numpy as np
from ultralytics import YOLO

# Init app
app = Flask(__name__)
socketio = SocketIO(app, async_mode='threading')

# Load YOLO model
model = YOLO("best.pt")

# Weapon classes (change according to your dataset)
WEAPON_CLASSES = ["weapon", "gun", "pistol"]

def process_frame(frame):
    results = model(frame)

    detected = False
    labels = []
    detections = []

    for r in results:
        boxes = r.boxes

        if boxes is not None:
            for box in boxes:
                cls_id = int(box.cls[0])
                conf = float(box.conf[0])
                label = model.names[cls_id]

                if conf > 0.4:
                    labels.append(label)
                    x1, y1, x2, y2 = map(float, box.xyxy[0])
                    detections.append({
                        'label': label,
                        'confidence': conf,
                        'bbox': [x1, y1, x2, y2],
                        'is_weapon': label in WEAPON_CLASSES
                    })

                if label in WEAPON_CLASSES and conf > 0.4:
                    detected = True

    return detected, labels, detections


@socketio.on('video_frame')
def handle_frame(data):
    try:
        image_data = None
        camera_id = 'unknown'

        if isinstance(data, dict):
            image_data = data.get('image')
            camera_id = data.get('cameraId', camera_id)
        else:
            image_data = data

        if not image_data or ',' not in image_data:
            raise ValueError('Invalid image payload')

        img_data = base64.b64decode(image_data.split(',')[1])
        np_arr = np.frombuffer(img_data, np.uint8)
        frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

        if frame is None:
            raise ValueError('Unable to decode frame')

        frame = cv2.resize(frame, (320, 240))  # Resize for faster processing
        detected, labels, detections = process_frame(frame)

        emit('processed_frame', {
            "cameraId": camera_id,
            "alert": detected,
            "detectedLabels": labels,
            "detections": detections,
            "threatType": 'weapon' if detected else 'no-threat'
        })

    except Exception as e:
        print("Error:", e)


if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000)