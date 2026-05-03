import os
import time
import threading
import cv2
from datetime import datetime
from typing import Dict, List, Optional, Any
from collections import defaultdict
from database import get_db

# Alert management
class AlertManager:
    """Manages alert debouncing, tracking, and recording"""
    
    def __init__(self, alert_timeout_seconds: int = 60, recording_duration: int = 60):
        """
        Initialize alert manager
        
        Args:
            alert_timeout_seconds: Wait this long before sending alert (default 60 sec)
            recording_duration: Record for this long after detection (default 60 sec)
        """
        self.alert_timeout = alert_timeout_seconds
        self.recording_duration = recording_duration
        
        # Track active detections per camera
        self.active_detections: Dict[str, Dict[str, Any]] = {}
        self.alert_timers: Dict[str, threading.Timer] = {}
        self.recording_threads: Dict[str, threading.Thread] = {}
        self.lock = threading.Lock()
        
        # Create recordings directory
        self.recordings_dir = os.path.join(os.path.dirname(__file__), 'recordings')
        os.makedirs(self.recordings_dir, exist_ok=True)
    
    def add_detection(self, camera_id: str, alert_type: str, camera_name: str, 
                     image: Any, detections: List[Dict], user_email: Optional[str] = None) -> None:
        """
        Add a detection and potentially trigger alert
        
        Args:
            camera_id: Camera identifier
            alert_type: 'weapon', 'shoplifting', or 'no-threat'
            camera_name: Human-readable camera name
            image: OpenCV image frame
            detections: List of detection bounding boxes
            user_email: User email for alert notification
        """
        with self.lock:
            # If no threat, cancel any pending alert
            if alert_type == 'no-threat':
                self._cancel_alert(camera_id)
                return
            
            # Update active detection
            current_time = time.time()
            detection_key = f"{camera_id}_{alert_type}"
            
            # If this is a new detection, start timer
            if detection_key not in self.active_detections:
                self.active_detections[detection_key] = {
                    'alert_type': alert_type,
                    'camera_id': camera_id,
                    'camera_name': camera_name,
                    'first_detected': current_time,
                    'last_detected': current_time,
                    'image': image.copy() if image is not None else None,
                    'detections': detections,
                    'email_sent': False,
                    'user_email': user_email,
                }
                
                # Start timer for this alert
                self._start_alert_timer(detection_key)
            else:
                # Update detection
                self.active_detections[detection_key]['last_detected'] = current_time
                self.active_detections[detection_key]['image'] = image.copy() if image is not None else None
                self.active_detections[detection_key]['detections'] = detections
    
    def _start_alert_timer(self, detection_key: str) -> None:
        """Start timer for alert (will trigger after timeout)"""
        def send_alert():
            with self.lock:
                if detection_key in self.active_detections:
                    detection = self.active_detections[detection_key]
                    
                    # Mark as alert sent
                    detection['email_sent'] = True
                    
                    # Save to MongoDB and send email in separate thread
                    alert_doc = self._save_alert_to_db(detection)
                    
                    # Send email asynchronously
                    if detection.get('user_email') and alert_doc:
                        self._send_alert_email_async(detection, alert_doc)
                    
                    print(f"✓ Alert triggered for {detection['camera_id']}: {detection['alert_type']} " +
                          f"(detected for {self.alert_timeout}s)")
        
        # Cancel existing timer for this detection
        if detection_key in self.alert_timers:
            self.alert_timers[detection_key].cancel()
        
        # Create new timer
        timer = threading.Timer(self.alert_timeout, send_alert)
        timer.daemon = True
        timer.start()
        self.alert_timers[detection_key] = timer
    
    def _cancel_alert(self, camera_id: str) -> None:
        """Cancel pending alerts for a camera"""
        keys_to_remove = [k for k in self.active_detections.keys() if k.startswith(camera_id)]
        
        for key in keys_to_remove:
            # Cancel timer
            if key in self.alert_timers:
                self.alert_timers[key].cancel()
                del self.alert_timers[key]
            
            # Remove detection
            del self.active_detections[key]
    
    def _save_alert_to_db(self, detection: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Save alert to MongoDB and return alert document"""
        try:
            db = get_db()
            alerts = db['alerts']
            
            alert_doc = {
                'camera_id': detection['camera_id'],
                'camera_name': detection['camera_name'],
                'alert_type': detection['alert_type'],
                'timestamp': datetime.utcnow(),
                'duration_seconds': int(detection['last_detected'] - detection['first_detected']),
                'detections_count': len(detection['detections']),
                'email_sent': detection['email_sent'],
                'user_email': detection.get('user_email'),
            }
            
            # Save image if available
            if detection['image'] is not None:
                image_filename = self._save_image(detection['image'], detection)
                alert_doc['image_path'] = image_filename
            
            # Start video recording
            video_filename = self._start_recording(detection)
            if video_filename:
                alert_doc['video_path'] = video_filename
            
            result = alerts.insert_one(alert_doc)
            print(f"✓ Alert saved to MongoDB: {result.inserted_id}")
            
            return alert_doc
            
        except Exception as e:
            print(f"✗ Error saving alert to database: {e}")
            return None
    
    def _send_alert_email_async(self, detection: Dict[str, Any], alert_doc: Dict[str, Any]) -> None:
        """Send alert email in a separate thread to avoid blocking"""
        def send_email():
            try:
                from email_service import send_alert_email
                
                image_path = alert_doc.get('image_path')
                video_path = alert_doc.get('video_path')
                
                # Full paths to files
                if image_path:
                    image_path = os.path.join(self.recordings_dir, image_path)
                if video_path:
                    video_path = os.path.join(self.recordings_dir, video_path)
                
                success = send_alert_email(
                    recipient_email=detection['user_email'],
                    alert_type=detection['alert_type'],
                    camera_name=detection['camera_name'],
                    image_path=image_path if image_path and os.path.exists(image_path) else None,
                    video_path=video_path if video_path and os.path.exists(video_path) else None
                )
                
                if success:
                    print(f"✓ Alert email sent to {detection['user_email']}")
                else:
                    print(f"✗ Failed to send alert email to {detection['user_email']}")
                    
            except Exception as e:
                print(f"✗ Error sending alert email: {e}")
        
        # Send email in background thread
        email_thread = threading.Thread(target=send_email, daemon=True)
        email_thread.start()
    
    def _save_image(self, image: Any, detection: Dict[str, Any]) -> Optional[str]:
        """Save detection image to disk"""
        try:
            timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S_%f')[:-3]
            filename = f"{detection['camera_id']}_{detection['alert_type']}_{timestamp}.jpg"
            filepath = os.path.join(self.recordings_dir, filename)
            
            cv2.imwrite(filepath, image)
            print(f"✓ Alert image saved: {filepath}")
            return filename
            
        except Exception as e:
            print(f"✗ Error saving alert image: {e}")
            return None
    
    def _start_recording(self, detection: Dict[str, Any]) -> Optional[str]:
        """Start video recording for alert"""
        camera_id = detection['camera_id']
        
        # Don't start multiple recordings for same camera
        if camera_id in self.recording_threads:
            return None
        
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        filename = f"{camera_id}_{detection['alert_type']}_{timestamp}.mp4"
        filepath = os.path.join(self.recordings_dir, filename)
        
        # Create a thread for recording (in real app, would need frame buffer)
        def record():
            try:
                # Placeholder for actual recording logic
                # In production, this would need frame buffer from WebSocket
                time.sleep(self.recording_duration)
                print(f"✓ Recording completed: {filename}")
            except Exception as e:
                print(f"✗ Error recording: {e}")
            finally:
                with self.lock:
                    if camera_id in self.recording_threads:
                        del self.recording_threads[camera_id]
        
        thread = threading.Thread(target=record, daemon=True)
        thread.start()
        self.recording_threads[camera_id] = thread
        
        return filename
    
    def get_active_alerts(self) -> List[Dict[str, Any]]:
        """Get all active alerts"""
        with self.lock:
            return list(self.active_detections.values())
    
    def clear_detection(self, camera_id: str) -> None:
        """Clear detection for camera"""
        with self.lock:
            self._cancel_alert(camera_id)


# Global alert manager instance
alert_manager = AlertManager(alert_timeout_seconds=60, recording_duration=60)
