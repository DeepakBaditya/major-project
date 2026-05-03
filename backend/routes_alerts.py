from flask import Blueprint, request, jsonify
from bson.objectid import ObjectId
from datetime import datetime, timedelta
from database import get_db
from auth import token_required

alerts_bp = Blueprint('alerts', __name__, url_prefix='/api/alerts')

@alerts_bp.route('/history', methods=['GET'])
@token_required
def get_alerts_history():
    """Get alert history with pagination"""
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 50, type=int)
        alert_type = request.args.get('type', None)
        camera_id = request.args.get('camera_id', None)
        
        db = get_db()
        alerts = db['alerts']
        
        # Build query filter
        query_filter = {'$or': [{'user_email': request.email}, {'user_email': None}]}
        if alert_type:
            query_filter['alert_type'] = alert_type
        if camera_id:
            query_filter['camera_id'] = camera_id
        
        # Get total count
        total_count = alerts.count_documents(query_filter)
        
        # Fetch alerts with pagination
        skip = (page - 1) * limit
        alert_list = list(alerts.find(query_filter)
                         .sort('timestamp', -1)
                         .skip(skip)
                         .limit(limit))
        
        # Format alerts
        formatted_alerts = []
        for alert in alert_list:
            formatted_alerts.append({
                'id': str(alert['_id']),
                'camera_id': alert.get('camera_id', ''),
                'camera_name': alert.get('camera_name', ''),
                'alert_type': alert.get('alert_type', ''),
                'timestamp': alert.get('timestamp').isoformat() if alert.get('timestamp') else '',
                'duration_seconds': alert.get('duration_seconds', 0),
                'detections_count': alert.get('detections_count', 0),
                'alert_message': alert.get('alert_message', ''),
                'has_image': bool(alert.get('has_image', False)),
                'image_url': alert.get('image_url'),
                'video_path': alert.get('video_path'),
                'video_url': alert.get('video_url'),
                'video_extension': alert.get('video_extension'),
                'email_sent': alert.get('email_sent', False),
            })
        
        return jsonify({
            'alerts': formatted_alerts,
            'total_count': total_count,
            'page': page,
            'limit': limit,
            'total_pages': (total_count + limit - 1) // limit,
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@alerts_bp.route('/<alert_id>', methods=['GET'])
@token_required
def get_alert_detail(alert_id):
    """Get detailed alert information"""
    try:
        db = get_db()
        alerts = db['alerts']
        
        alert = alerts.find_one({'_id': ObjectId(alert_id), 'user_email': request.email})
        if not alert:
            return jsonify({'error': 'Alert not found'}), 404
        
        return jsonify({
            'alert': {
                'id': str(alert['_id']),
                'camera_id': alert.get('camera_id', ''),
                'camera_name': alert.get('camera_name', ''),
                'alert_type': alert.get('alert_type', ''),
                'timestamp': alert.get('timestamp').isoformat() if alert.get('timestamp') else '',
                'duration_seconds': alert.get('duration_seconds', 0),
                'detections_count': alert.get('detections_count', 0),
                'alert_message': alert.get('alert_message', ''),
                'has_image': bool(alert.get('has_image', False)),
                'image_url': alert.get('image_url'),
                'video_path': alert.get('video_path'),
                'video_url': alert.get('video_url'),
                'video_extension': alert.get('video_extension'),
                'email_sent': alert.get('email_sent', False),
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@alerts_bp.route('/download/<filename>', methods=['GET'])
@token_required
def download_alert_file(filename):
    """Download alert image or video"""
    try:
        import os
        from flask import send_file
        
        # Security: validate filename to prevent directory traversal
        if '..' in filename or '/' in filename or '\\' in filename:
            return jsonify({'error': 'Invalid filename'}), 400
        
        recordings_dir = os.path.join(os.path.dirname(__file__), 'recordings')
        filepath = os.path.join(recordings_dir, filename)
        
        # Verify file exists and is in recordings directory
        if not os.path.exists(filepath) or not filepath.startswith(recordings_dir):
            return jsonify({'error': 'File not found'}), 404
        
        return send_file(filepath, as_attachment=True)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@alerts_bp.route('/statistics', methods=['GET'])
@token_required
def get_alert_statistics():
    """Get alert statistics"""
    try:
        days = request.args.get('days', 7, type=int)
        
        db = get_db()
        alerts = db['alerts']
        
        # Get alerts from last N days
        start_date = datetime.utcnow() - timedelta(days=days)
        query = {'timestamp': {'$gte': start_date}}
        
        # Count by type
        weapon_count = alerts.count_documents({**query, 'alert_type': 'weapon'})
        shoplifting_count = alerts.count_documents({**query, 'alert_type': 'shoplifting'})
        
        # Count by camera
        pipeline = [
            {'$match': query},
            {'$group': {
                '_id': '$camera_id',
                'count': {'$sum': 1},
                'camera_name': {'$first': '$camera_name'}
            }},
            {'$sort': {'count': -1}}
        ]
        
        camera_stats = list(alerts.aggregate(pipeline))
        
        # Get email statistics
        email_sent_count = alerts.count_documents({**query, 'email_sent': True})
        
        return jsonify({
            'weapon_alerts': weapon_count,
            'shoplifting_alerts': shoplifting_count,
            'total_alerts': weapon_count + shoplifting_count,
            'email_sent_count': email_sent_count,
            'camera_statistics': [
                {
                    'camera_id': stat['_id'],
                    'camera_name': stat.get('camera_name', stat['_id']),
                    'alert_count': stat['count']
                }
                for stat in camera_stats
            ],
            'period_days': days,
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@alerts_bp.route('/test-email', methods=['POST'])
@token_required
def test_email():
    """Send test email (for Mailjet configuration verification)"""
    try:
        from email_service import send_test_email
        
        data = request.get_json()
        recipient_email = data.get('email')
        
        if not recipient_email:
            return jsonify({'error': 'Email address required'}), 400
        
        success = send_test_email(recipient_email)
        
        if success:
            return jsonify({'message': 'Test email sent successfully'}), 200
        else:
            return jsonify({'error': 'Failed to send test email'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500
