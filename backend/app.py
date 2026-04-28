import base64
import os
import time
from datetime import datetime
from typing import Any, Dict, Optional

import cv2
import numpy as np
import torch
from flask import Flask, request
from flask_cors import CORS
from flask_socketio import SocketIO, emit
from ultralytics import YOLO

# Patch to allow loading
import ultralytics.nn.tasks
original_torch_safe_load = ultralytics.nn.tasks.torch_safe_load

def patched_torch_safe_load(file):
    return torch.load(file, map_location='cpu', weights_only=False), file

ultralytics.nn.tasks.torch_safe_load = patched_torch_safe_load

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(ROOT_DIR, 'best.pt')

BACKEND_HOST = '0.0.0.0'
BACKEND_PORT = 8000

# Alert threshold for weapon detection (0.0 to 1.0)
ALERT_CONFIDENCE_THRESHOLD = float(os.getenv('ALERT_CONFIDENCE_THRESHOLD', '0.7'))

# Load YOLOv8 model once at startup.
device = 'cuda' if torch.cuda.is_available() else 'cpu'
print(f'Loading YOLO model on device: {device}')
print(f'Alert confidence threshold: {ALERT_CONFIDENCE_THRESHOLD}')
model = YOLO(MODEL_PATH)

app = Flask(__name__)
CORS(app, origins='*')
socketio = SocketIO(app, cors_allowed_origins='*', async_mode='threading')


@app.route('/health')
def health():
    return {'status': 'ok', 'model_loaded': True, 'device': device}


def decode_base64_image(image_data: str) -> Optional[np.ndarray]:
    if image_data.startswith('data:image'):
        _, image_data = image_data.split(',', 1)
    try:
        raw_bytes = base64.b64decode(image_data)
        image_array = np.frombuffer(raw_bytes, dtype=np.uint8)
        image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
        return image
    except Exception:
        return None


def parse_detections(result: Any) -> Dict[str, Any]:
    boxes = []
    if result.boxes is not None and len(result.boxes) > 0:
        xyxy = result.boxes.xyxy.cpu().numpy()
        confs = result.boxes.conf.cpu().numpy()
        classes = result.boxes.cls.cpu().numpy().astype(int)
        names = result.names
        for box, conf, cls in zip(xyxy, confs, classes):
            boxes.append({
                'x1': float(box[0]),
                'y1': float(box[1]),
                'x2': float(box[2]),
                'y2': float(box[3]),
                'confidence': float(conf),
                'classId': int(cls),
                'label': names.get(int(cls), 'object'),
            })
    return {'boxes': boxes}


@socketio.on('connect')
def handle_connect():
    print(f'Client connected: {request.sid}')
    emit('status', {'message': 'connected'})


@socketio.on('disconnect')
def handle_disconnect():
    print(f'Client disconnected: {request.sid}')


@socketio.on('frame')
def handle_frame(payload: Dict[str, Any]):
    image_data = payload.get('image')
    camera_id = payload.get('cameraId', 'camera-1')

    if not image_data:
        emit('error', {'message': 'Missing image data'})
        return

    image = decode_base64_image(image_data)
    if image is None:
        emit('error', {'message': 'Invalid image data'})
        return

    start_time = time.perf_counter()
    results = model(image, device=device, imgsz=640, conf=0.3, verbose=False)
    elapsed = time.perf_counter() - start_time

    result = results[0]
    detection = parse_detections(result)
    alert_type = 'weapon' if len(detection['boxes']) > 0 else 'no-threat'
    timestamp = datetime.utcnow().isoformat() + 'Z'

    payload_out = {
        'cameraId': camera_id,
        'alertType': alert_type,
        'timestamp': timestamp,
        'detections': detection['boxes'],
        'inferenceTimeMs': round(elapsed * 1000, 1),
    }

    emit('detection', payload_out)

    # Check if any weapon detection exceeds threshold
    weapon_detected = any(
        box['label'].lower() == 'weapon' and box['confidence'] > ALERT_CONFIDENCE_THRESHOLD
        for box in detection['boxes']
    )

    if weapon_detected:
        alert_payload = {
            'id': f'alert-{int(time.time() * 1000)}',
            'cameraId': camera_id,
            'cameraName': payload.get('cameraName', camera_id),
            'type': 'weapon',
            'timestamp': timestamp,
        }
        emit('alert', alert_payload)


if __name__ == '__main__':
    socketio.run(app, host=BACKEND_HOST, port=BACKEND_PORT, debug=True)
