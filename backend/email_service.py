import os
from mailjet_rest import Client
from datetime import datetime

MAILJET_API_KEY = os.getenv('MAILJET_API_KEY', '')
MAILJET_API_SECRET = os.getenv('MAILJET_API_SECRET', '')
SENDER_EMAIL = os.getenv('SENDER_EMAIL', 'noreply@securitysystem.com')
SENDER_NAME = os.getenv('SENDER_NAME', 'Security Alert System')

mailjet = Client(auth=(MAILJET_API_KEY, MAILJET_API_SECRET)) if MAILJET_API_KEY else None

def send_alert_email(recipient_email: str, alert_type: str, camera_name: str, 
                     image_path: str = None, video_path: str = None) -> bool:
    """
    Send alert email via Mailjet with attachment
    
    Args:
        recipient_email: Email to send to
        alert_type: 'weapon' or 'shoplifting'
        camera_name: Name of camera that detected alert
        image_path: Path to alert image (optional)
        video_path: Path to alert video (optional)
    
    Returns:
        True if sent successfully, False otherwise
    """
    if not mailjet:
        print(f"⚠️  Mailjet not configured. Alert would be sent to {recipient_email}")
        return False
    
    try:
        alert_type_label = "Weapon Detected" if alert_type == 'weapon' else "Shoplifting Detected"
        
        data = {
            'FromEmail': SENDER_EMAIL,
            'FromName': SENDER_NAME,
            'Subject': f'🚨 {alert_type_label} - {camera_name}',
            'Text-part': f"""
Security Alert Notification

Alert Type: {alert_type_label}
Camera: {camera_name}
Time: {datetime.utcnow().isoformat()}

An alert has been detected on your security camera.
Please review the attached image and video for details.

---
Security Monitoring System
""",
            'Html-part': f"""
<html>
  <body style="font-family: Arial, sans-serif; background: #f4f4f4; padding: 20px;">
    <div style="max-width: 600px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; border-left: 4px solid {'#ff0000' if alert_type == 'weapon' else '#ff8800'};">
      <h2 style="color: {'#ff0000' if alert_type == 'weapon' else '#ff8800'}; margin: 0 0 10px 0;">
        🚨 {alert_type_label}
      </h2>
      <p style="margin: 10px 0; font-size: 16px;">
        <strong>Camera:</strong> {camera_name}
      </p>
      <p style="margin: 10px 0; font-size: 14px; color: #666;">
        <strong>Time:</strong> {datetime.utcnow().isoformat()}
      </p>
      <hr style="border: none; border-top: 1px solid #eee; margin: 20px 0;">
      <p style="color: #666; margin: 10px 0;">
        An alert has been detected on your security camera. Please review the attached evidence and take appropriate action if necessary.
      </p>
      <p style="color: #999; font-size: 12px; margin-top: 20px;">
        Security Monitoring System
      </p>
    </div>
  </body>
</html>
""",
            'Recipients': [
                {'Email': recipient_email}
            ],
        }
        
        # Add attachments
        attachments = []
        
        if image_path and os.path.exists(image_path):
            try:
                with open(image_path, 'rb') as f:
                    import base64
                    image_content = base64.b64encode(f.read()).decode('utf-8')
                    attachments.append({
                        'Content-type': 'image/jpeg',
                        'Filename': os.path.basename(image_path),
                        'Base64Content': image_content,
                    })
            except Exception as e:
                print(f"Error attaching image: {e}")
        
        if video_path and os.path.exists(video_path):
            try:
                with open(video_path, 'rb') as f:
                    import base64
                    video_content = base64.b64encode(f.read()).decode('utf-8')
                    attachments.append({
                        'Content-type': 'video/mp4',
                        'Filename': os.path.basename(video_path),
                        'Base64Content': video_content,
                    })
            except Exception as e:
                print(f"Error attaching video: {e}")
        
        if attachments:
            data['Attachments'] = attachments
        
        result = mailjet.send.create(data=data)
        
        if result.status_code == 200:
            print(f"✓ Alert email sent to {recipient_email}")
            return True
        else:
            print(f"✗ Failed to send alert email: {result.status_code}")
            return False
            
    except Exception as e:
        print(f"✗ Error sending alert email: {e}")
        return False

def send_test_email(recipient_email: str) -> bool:
    """Send a test email to verify Mailjet configuration"""
    if not mailjet:
        print("✗ Mailjet not configured")
        return False
    
    try:
        data = {
            'FromEmail': SENDER_EMAIL,
            'FromName': SENDER_NAME,
            'Subject': '✓ Test Email - Security System',
            'Text-part': 'This is a test email from the Security Monitoring System.',
            'Html-part': '<p>This is a test email from the <strong>Security Monitoring System</strong>.</p>',
            'Recipients': [{'Email': recipient_email}],
        }
        
        result = mailjet.send.create(data=data)
        
        if result.status_code == 200:
            print(f"✓ Test email sent to {recipient_email}")
            return True
        else:
            print(f"✗ Failed to send test email: {result.status_code}")
            return False
            
    except Exception as e:
        print(f"✗ Error sending test email: {e}")
        return False
