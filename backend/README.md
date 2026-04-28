# YOLOv8 Detection Backend

This backend runs the `best.pt` YOLOv8 detection model and exposes a Socket.IO endpoint for live video frame detection.

## Setup

1. Create a Python virtual environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

3. (Optional) Set alert confidence threshold:

   ```powershell
   $env:ALERT_CONFIDENCE_THRESHOLD = "0.7"
   ```

4. Start the backend:
   ```powershell
   python app.py
   ```

## Socket.IO events

- Client emits `frame` with payload:

  ```json
  {
    "cameraId": "cam-001",
    "cameraName": "Main Entrance",
    "image": "data:image/jpeg;base64,..."
  }
  ```

- Server emits `detection` responses:

  ```json
  {
    "cameraId": "cam-001",
    "alertType": "weapon|no-threat",
    "timestamp": "2026-04-27T12:00:00Z",
    "detections": [
      {
        "x1": 128.3,
        "y1": 42.1,
        "x2": 448.9,
        "y2": 312.7,
        "confidence": 0.93,
        "classId": 0,
        "label": "weapon"
      }
    ],
    "inferenceTimeMs": 68.4
  }
  ```

- Server emits `alert` when weapons are detected:
  ```json
  {
    "id": "alert-1682500000000",
    "cameraId": "cam-001",
    "cameraName": "Main Entrance",
    "type": "weapon",
    "timestamp": "2026-04-27T12:00:00Z"
  }
  ```
