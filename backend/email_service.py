import base64
import os
from datetime import datetime

from mailjet_rest import Client

MAILJET_API_KEY = os.getenv('MAILJET_API_KEY', '')
MAILJET_API_SECRET = os.getenv('MAILJET_API_SECRET', '')
SENDER_EMAIL = os.getenv('SENDER_EMAIL', 'noreply@securitysystem.com')
SENDER_NAME = os.getenv('SENDER_NAME', 'security_assets')

mailjet = Client(auth=(MAILJET_API_KEY, MAILJET_API_SECRET), version='v3.1') if MAILJET_API_KEY and MAILJET_API_SECRET else None


def _encode_attachment_bytes(filename: str, content_type: str, content: bytes) -> dict:
    return {
        'ContentType': content_type,
        'Filename': filename,
        'Base64Content': base64.b64encode(content).decode('utf-8'),
    }


def _encode_attachment(path: str, content_type: str) -> dict:
    with open(path, 'rb') as f:
        return {
            'ContentType': content_type,
            'Filename': os.path.basename(path),
            'Base64Content': base64.b64encode(f.read()).decode('utf-8'),
        }


def send_alert_email(
    recipient_email: str,
    alert_type: str,
    camera_name: str,
    image_path: str = None,
    video_path: str = None,
    image_bytes: bytes = None,
) -> bool:
    if not mailjet:
        print(f"Mailjet not configured. Alert would be sent to {recipient_email}")
        return False

    try:
        alert_type_label = 'Weapon Detected' if alert_type == 'weapon' else 'Shoplifting Detected'
        now_iso = datetime.utcnow().isoformat() + 'Z'

        message = {
            'From': {'Email': SENDER_EMAIL, 'Name': SENDER_NAME},
            'To': [{'Email': recipient_email}],
            'Subject': f'ALERT: {alert_type_label} - {camera_name}',
            'TextPart': (
                'Security Alert Notification\n\n'
                f'Alert Type: {alert_type_label}\n'
                f'Camera: {camera_name}\n'
                f'Time: {now_iso}\n\n'
                'A threat was detected. Please review attached evidence.'
            ),
            'HTMLPart': (
                '<h3>Security Alert Notification</h3>'
                f'<p><b>Alert Type:</b> {alert_type_label}</p>'
                f'<p><b>Camera:</b> {camera_name}</p>'
                f'<p><b>Time:</b> {now_iso}</p>'
                '<p>Threat detected. Please review attached evidence.</p>'
            ),
        }

        attachments = []
        if image_bytes:
            attachments.append(_encode_attachment_bytes('alert.jpg', 'image/jpeg', image_bytes))
        elif image_path and os.path.exists(image_path):
            attachments.append(_encode_attachment(image_path, 'image/jpeg'))
        if video_path and os.path.exists(video_path):
            attachments.append(_encode_attachment(video_path, 'video/mp4'))
        if attachments:
            message['Attachments'] = attachments

        result = mailjet.send.create(data={'Messages': [message]})
        if result.status_code in (200, 201):
            print(f"Alert email sent to {recipient_email}")
            return True

        print(f"Failed to send alert email: {result.status_code}")
        return False
    except Exception as exc:
        print(f"Error sending alert email: {exc}")
        return False


def send_test_email(recipient_email: str) -> bool:
    if not mailjet:
        print('Mailjet not configured')
        return False

    try:
        result = mailjet.send.create(
            data={
                'Messages': [
                    {
                        'From': {'Email': SENDER_EMAIL, 'Name': SENDER_NAME},
                        'To': [{'Email': recipient_email}],
                        'Subject': 'Test Email - Security System',
                        'TextPart': 'This is a test email from the Security Monitoring System.',
                        'HTMLPart': '<p>This is a test email from the <strong>Security Monitoring System</strong>.</p>',
                    }
                ]
            }
        )

        if result.status_code in (200, 201):
            print(f"Test email sent to {recipient_email}")
            return True

        print(f"Failed to send test email: {result.status_code}")
        return False
    except Exception as exc:
        print(f"Error sending test email: {exc}")
        return False
