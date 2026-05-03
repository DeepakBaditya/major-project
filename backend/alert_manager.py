import os
import time
import threading
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional

import cv2

from cloudinary_service import upload_image_bytes, upload_video_file
from database import get_db


class AlertManager:
    """Manages alert debounce, recording, email delivery, and DB persistence."""

    def __init__(
        self,
        alert_timeout_seconds: int = 0,
        recording_duration: int = 60,
        alert_cooldown_seconds: int = 10,
    ):
        self.alert_timeout = alert_timeout_seconds
        self.recording_duration = recording_duration
        self.alert_cooldown_seconds = alert_cooldown_seconds

        self.active_detections: Dict[str, Dict[str, Any]] = {}
        self.alert_timers: Dict[str, threading.Timer] = {}
        self.recording_state: Dict[str, Dict[str, Any]] = {}
        self.last_alert_sent_at: Dict[str, float] = {}
        self.lock = threading.RLock()
        self.on_alert_callback: Optional[Callable[[Dict[str, Any]], None]] = None

        self.recordings_dir = os.path.join(os.path.dirname(__file__), "recordings")
        os.makedirs(self.recordings_dir, exist_ok=True)

    def set_alert_callback(self, callback: Callable[[Dict[str, Any]], None]) -> None:
        self.on_alert_callback = callback

    def add_detection(
        self,
        camera_id: str,
        alert_type: str,
        camera_name: str,
        image: Any,
        detections: List[Dict[str, Any]],
        user_email: Optional[str] = None,
    ) -> None:
        current_time = time.time()

        with self.lock:
            self._write_recording_frame(camera_id, image, current_time)

            if alert_type == "no-threat":
                self._cancel_alert(camera_id)
                self._stop_recording_if_idle(camera_id, current_time)
                return

            self._start_or_refresh_recording(camera_id, camera_name, alert_type, image, current_time, user_email)

            detection_key = f"{camera_id}_{alert_type}"
            if detection_key not in self.active_detections:
                self.active_detections[detection_key] = {
                    "alert_type": alert_type,
                    "camera_id": camera_id,
                    "camera_name": camera_name,
                    "first_detected": current_time,
                    "last_detected": current_time,
                    "image": image.copy() if image is not None else None,
                    "detections": detections,
                    "email_sent": False,
                    "user_email": user_email,
                }
                self._start_alert_timer(detection_key)
            else:
                detection = self.active_detections[detection_key]
                detection["last_detected"] = current_time
                detection["image"] = image.copy() if image is not None else None
                detection["detections"] = detections
                detection["user_email"] = user_email or detection.get("user_email")

    def _start_alert_timer(self, detection_key: str) -> None:
        def send_alert() -> None:
            alert_payload: Optional[Dict[str, Any]] = None
            with self.lock:
                if detection_key not in self.active_detections:
                    return

                detection = self.active_detections[detection_key]
                detection["email_sent"] = True

                # Cooldown rule: first alert is immediate, but suppress repeated
                # alerts for same camera/type within alert_cooldown_seconds.
                cooldown_key = f"{detection['camera_id']}_{detection['alert_type']}"
                last_sent = self.last_alert_sent_at.get(cooldown_key)
                now_ts = time.time()
                if last_sent is not None and (now_ts - last_sent) < self.alert_cooldown_seconds:
                    print(
                        f"Alert suppressed for {cooldown_key}; "
                        f"cooldown {self.alert_cooldown_seconds}s active."
                    )
                    return

                alert_doc = self._save_alert_to_db(detection)
                self.last_alert_sent_at[cooldown_key] = now_ts

                if detection.get("user_email") and alert_doc:
                    self._send_alert_email_async(detection, alert_doc)

                alert_payload = {
                    "id": str(alert_doc.get("_id", f"alert-{int(time.time() * 1000)}")) if alert_doc else f"alert-{int(time.time() * 1000)}",
                    "cameraId": detection["camera_id"],
                    "cameraName": detection["camera_name"],
                    "type": detection["alert_type"],
                    "timestamp": datetime.utcnow().isoformat() + "Z",
                }

            if alert_payload and self.on_alert_callback:
                try:
                    self.on_alert_callback(alert_payload)
                except Exception as exc:
                    print(f"Failed to emit alert callback: {exc}")

        if detection_key in self.alert_timers:
            self.alert_timers[detection_key].cancel()

        if self.alert_timeout <= 0:
            send_alert()
            return

        timer = threading.Timer(self.alert_timeout, send_alert)
        timer.daemon = True
        timer.start()
        self.alert_timers[detection_key] = timer

    def _cancel_alert(self, camera_id: str) -> None:
        keys_to_remove = [k for k in self.active_detections.keys() if k.startswith(camera_id)]
        for key in keys_to_remove:
            if key in self.alert_timers:
                self.alert_timers[key].cancel()
                del self.alert_timers[key]
            del self.active_detections[key]

    def _save_alert_to_db(self, detection: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        try:
            db = get_db()
            alerts = db["alerts"]

            duration_seconds = int(detection["last_detected"] - detection["first_detected"])
            alert_message = (
                f"{detection['alert_type'].title()} detected on {detection['camera_name']} "
                f"for {duration_seconds} seconds."
            )

            image_url = None
            image_public_id = None
            image_bytes: Optional[bytes] = None

            if detection["image"] is not None:
                ok, encoded = cv2.imencode(".jpg", detection["image"])
                if ok:
                    image_bytes = encoded.tobytes()

            alert_doc: Dict[str, Any] = {
                "camera_id": detection["camera_id"],
                "camera_name": detection["camera_name"],
                "alert_type": detection["alert_type"],
                "alert_message": alert_message,
                "timestamp": datetime.utcnow(),
                "duration_seconds": duration_seconds,
                "detections_count": len(detection["detections"]),
                "email_sent": detection["email_sent"],
                "user_email": detection.get("user_email"),
                "has_image": image_bytes is not None,
                "image_url": None,
                "image_public_id": None,
                "image_upload_error": None,
            }

            recording = self.recording_state.get(detection["camera_id"])
            if recording:
                alert_doc["video_path"] = recording.get("filename")

            result = alerts.insert_one(alert_doc)
            alert_doc["_id"] = result.inserted_id

            # Upload image after DB insert so Cloudinary failures do not block alert persistence.
            if image_bytes:
                try:
                    upload = upload_image_bytes(
                        image_bytes=image_bytes,
                        public_id=f"{detection['camera_id']}_{detection['alert_type']}_{int(time.time())}",
                    )
                    if upload:
                        image_url, image_public_id = upload
                        alerts.update_one(
                            {"_id": result.inserted_id},
                            {
                                "$set": {
                                    "image_url": image_url,
                                    "image_public_id": image_public_id,
                                }
                            },
                        )
                        alert_doc["image_url"] = image_url
                        alert_doc["image_public_id"] = image_public_id
                except Exception as exc:
                    print(f"Cloudinary image upload failed, alert kept in DB: {exc}")
                    alerts.update_one(
                        {"_id": result.inserted_id},
                        {"$set": {"image_upload_error": str(exc)}},
                    )

            if recording:
                recording["alert_id"] = result.inserted_id
                recording["user_email"] = detection.get("user_email")

            alert_doc["image_bytes"] = image_bytes
            return alert_doc
        except Exception as exc:
            print(f"Error saving alert to database: {exc}")
            return None

    def _send_alert_email_async(self, detection: Dict[str, Any], alert_doc: Dict[str, Any]) -> None:
        def send_email() -> None:
            try:
                from email_service import send_alert_email

                success = send_alert_email(
                    recipient_email=detection["user_email"],
                    alert_type=detection["alert_type"],
                    camera_name=detection["camera_name"],
                    image_bytes=alert_doc.get("image_bytes"),
                    video_path=None,
                )

                if not success:
                    print(f"Failed to send alert email to {detection['user_email']}")
            except Exception as exc:
                print(f"Error sending alert email: {exc}")

        threading.Thread(target=send_email, daemon=True).start()

    def _next_video_filename(self, camera_id: str, alert_type: str) -> str:
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        index = 1
        while True:
            filename = f"{camera_id}_{alert_type}_{timestamp}_{index:03d}.mp4"
            filepath = os.path.join(self.recordings_dir, filename)
            if not os.path.exists(filepath):
                return filename
            index += 1

    def _start_or_refresh_recording(
        self,
        camera_id: str,
        camera_name: str,
        alert_type: str,
        image: Any,
        now: float,
        user_email: Optional[str],
    ) -> None:
        state = self.recording_state.get(camera_id)
        if state is None:
            if image is None:
                return

            height, width = image.shape[:2]
            filename = self._next_video_filename(camera_id, alert_type)
            filepath = os.path.join(self.recordings_dir, filename)

            writer = cv2.VideoWriter(filepath, cv2.VideoWriter_fourcc(*"mp4v"), 2.0, (width, height))

            self.recording_state[camera_id] = {
                "writer": writer,
                "filename": filename,
                "filepath": filepath,
                "camera_name": camera_name,
                "alert_type": alert_type,
                "started_at": now,
                "last_detection_time": now,
                "user_email": user_email,
                "alert_id": None,
            }
        else:
            state["last_detection_time"] = now
            state["alert_type"] = alert_type
            state["user_email"] = user_email or state.get("user_email")

    def _write_recording_frame(self, camera_id: str, image: Any, now: float) -> None:
        state = self.recording_state.get(camera_id)
        if state and image is not None:
            try:
                state["writer"].write(image)
            except Exception as exc:
                print(f"Failed to write recording frame: {exc}")

        self._stop_recording_if_idle(camera_id, now)

    def _stop_recording_if_idle(self, camera_id: str, now: float) -> None:
        state = self.recording_state.get(camera_id)
        if not state:
            return

        if now - state["last_detection_time"] < self.recording_duration:
            return

        try:
            state["writer"].release()
        except Exception as exc:
            print(f"Failed to stop recording: {exc}")

        video_url = None
        video_public_id = None
        video_ext = "mp4"
        video_upload_error = None

        try:
            upload = upload_video_file(
                video_path=state["filepath"],
                public_id=os.path.splitext(state["filename"])[0],
            )
            if upload:
                video_url, video_public_id, video_ext = upload
        except Exception as exc:
            print(f"Failed to upload video to Cloudinary: {exc}")
            video_upload_error = str(exc)

        try:
            db = get_db()
            videos = db["alert_videos"]
            videos.insert_one(
                {
                    "camera_id": camera_id,
                    "camera_name": state.get("camera_name"),
                    "alert_type": state.get("alert_type"),
                    "video_path": state.get("filename"),
                    "video_extension": video_ext,
                    "video_url": video_url,
                    "video_public_id": video_public_id,
                    "video_upload_error": video_upload_error,
                    "user_email": state.get("user_email"),
                    "started_at": datetime.utcfromtimestamp(state.get("started_at", now)),
                    "ended_at": datetime.utcnow(),
                    "created_at": datetime.utcnow(),
                }
            )

            if state.get("alert_id"):
                db["alerts"].update_one(
                    {"_id": state["alert_id"]},
                    {
                        "$set": {
                            "video_url": video_url,
                            "video_public_id": video_public_id,
                            "video_extension": video_ext,
                            "video_upload_error": video_upload_error,
                        }
                    },
                )
        except Exception as exc:
            print(f"Failed to save video metadata: {exc}")

        try:
            if os.path.exists(state["filepath"]):
                os.remove(state["filepath"])
        except Exception as exc:
            print(f"Failed to delete temp video file: {exc}")

        del self.recording_state[camera_id]

    def get_active_alerts(self) -> List[Dict[str, Any]]:
        with self.lock:
            return list(self.active_detections.values())

    def clear_detection(self, camera_id: str) -> None:
        with self.lock:
            self._cancel_alert(camera_id)
            self._stop_recording_if_idle(camera_id, time.time() + self.recording_duration + 1)


alert_manager = AlertManager(
    alert_timeout_seconds=0,
    recording_duration=60,
    alert_cooldown_seconds=10,
)
