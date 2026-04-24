from flask import Flask
from flask_socketio import SocketIO, emit
import base64
import cv2
import numpy as np
from ultralytics import YOLO

# Init app
app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

# Load YOLO model
model = YOLO("best.pt")

# Weapon classes (change according to your dataset)
WEAPON_CLASSES = ["weapon", "gun", "pistol"]

def process_frame(frame):
    results = model(frame)

    detected = False
    labels = []

    for r in results:
        boxes = r.boxes

        if boxes is not None:
            for box in boxes:
                cls_id = int(box.cls[0])
                conf = float(box.conf[0])
                label = model.names[cls_id]

                if conf > 0.4:
                    labels.append(label)

                if label in WEAPON_CLASSES and conf > 0.4:
                    detected = True

                # Draw bounding box
                color = (0, 0, 255) if label in WEAPON_CLASSES else (0, 255, 0)  # Red for weapons, green for others
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                cv2.putText(frame, f"{label} {conf:.2f}", 
                            (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX,
                            0.5, color, 2)

    return frame, detected, labels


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

        processed_frame, detected, labels = process_frame(frame)

        _, buffer = cv2.imencode('.jpg', processed_frame)
        jpg_as_text = base64.b64encode(buffer).decode('utf-8')

        emit('processed_frame', {
            "cameraId": camera_id,
            "image": "data:image/jpeg;base64," + jpg_as_text,
            "alert": detected,
            "detectedLabels": labels,
            "threatType": 'weapon' if detected else 'no-threat'
        })

    except Exception as e:
        print("Error:", e)


if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000)