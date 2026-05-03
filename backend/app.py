import base64
import os
import time
import threading
from datetime import datetime
from typing import Any, Dict, Optional

import cv2
import numpy as np
import torch
from dotenv import load_dotenv
from flask import Flask, request
from flask_cors import CORS
from flask_socketio import SocketIO, emit
from ultralytics import YOLO

# Import auth and database modules
from database import init_indexes, get_db
from routes_auth import auth_bp
from routes_alerts import alerts_bp
from alert_manager import alert_manager

# Patch to allow loading
import ultralytics.nn.tasks
original_torch_safe_load = ultralytics.nn.tasks.torch_safe_load

# Load environment variables from backend/.env
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

def patched_torch_safe_load(file):
    return torch.load(file, map_location='cpu', weights_only=False), file

ultralytics.nn.tasks.torch_safe_load = patched_torch_safe_load

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
WEAPON_MODEL_PATH = os.path.join(ROOT_DIR, 'best.pt')
SHOPLIFTING_MODEL_PATH = os.path.join(ROOT_DIR, 'shoplifting-best.pt')

BACKEND_HOST = '0.0.0.0'
BACKEND_PORT = 8000

# Alert threshold for weapon and shoplifting detection (0.0 to 1.0)
ALERT_CONFIDENCE_THRESHOLD = float(os.getenv('ALERT_CONFIDENCE_THRESHOLD', '0.7'))

# Load YOLOv8 models once at startup.
device = 'cuda' if torch.cuda.is_available() else 'cpu'
print(f'Loading YOLO models on device: {device}')
print(f'Alert confidence threshold: {ALERT_CONFIDENCE_THRESHOLD}')
weapon_model = YOLO(WEAPON_MODEL_PATH)
shoplifting_model = YOLO(SHOPLIFTING_MODEL_PATH)

app = Flask(__name__)
CORS(app, origins='*')
socketio = SocketIO(app, cors_allowed_origins='*', async_mode='threading')

# Initialize database
try:
    init_indexes()
except Exception as e:
    print(f"Warning: Database initialization failed: {e}")

# Register blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(alerts_bp)


def emit_delayed_alert(alert_payload: Dict[str, Any]) -> None:
    """Broadcast delayed alert events after alert manager confirms 60s detection."""
    socketio.emit('alert', alert_payload)


alert_manager.set_alert_callback(emit_delayed_alert)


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

def has_matching_detection(boxes: list, threshold: float, keywords: list[str]) -> bool:
    for box in boxes:
        label = str(box.get('label', '')).lower()
        confidence = float(box.get('confidence', 0.0))
        if confidence >= threshold and any(keyword in label for keyword in keywords):
            return True
    return False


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
    
    # Run both models
    weapon_results = weapon_model(image, device=device, imgsz=640, conf=0.3, verbose=False)
    shoplifting_results = shoplifting_model(image, device=device, imgsz=640, conf=0.3, verbose=False)
    
    elapsed = time.perf_counter() - start_time

    # Parse detections from both models
    weapon_detection = parse_detections(weapon_results[0])
    shoplifting_detection = parse_detections(shoplifting_results[0])
    
    # Combine all detections for display
    all_detections = weapon_detection['boxes'] + shoplifting_detection['boxes']
    
    # Determine alert type based on what was detected
    weapon_detected = has_matching_detection(
        weapon_detection['boxes'],
        ALERT_CONFIDENCE_THRESHOLD,
        ['weapon', 'gun', 'knife', 'pistol', 'rifle'],
    )
    shoplifting_detected = has_matching_detection(
        shoplifting_detection['boxes'],
        ALERT_CONFIDENCE_THRESHOLD,
        ['shoplifting', 'steal', 'theft'],
    )
    
    # Priority: weapon detection > shoplifting detection > no threat 
    if weapon_detected:
        alert_type = 'weapon'
    elif shoplifting_detected:
        alert_type = 'shoplifting'
    else:
        alert_type = 'no-threat'
    
    timestamp = datetime.utcnow().isoformat() + 'Z'

    payload_out = {
        'cameraId': camera_id,
        'alertType': alert_type,
        'timestamp': timestamp,
        'detections': all_detections,
        'inferenceTimeMs': round(elapsed * 1000, 1),
    }

    emit('detection', payload_out)

    # Always pass frame state to alert manager so it can debounce + manage recording lifecycle
    user_email = payload.get('userEmail')
    camera_name = payload.get('cameraName', camera_id)
    alert_manager.add_detection(
        camera_id=camera_id,
        alert_type=alert_type,
        camera_name=camera_name,
        image=image,
        detections=all_detections,
        user_email=user_email
    )


if __name__ == '__main__':
    socketio.run(app, host=BACKEND_HOST, port=BACKEND_PORT, debug=True)
