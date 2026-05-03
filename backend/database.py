import os
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

MONGODB_URI = os.getenv('MONGODB_URI', 'mongodb://localhost:27017')
DATABASE_NAME = 'security_system'

try:
    client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
    client.admin.command('ping')
    db = client[DATABASE_NAME]
    print(f"Connected to MongoDB at {MONGODB_URI}")
except ConnectionFailure:
    print(f"Failed to connect to MongoDB at {MONGODB_URI}")
    print("Make sure MongoDB is running. For local development, you can start it with: mongod")
    db = None


def get_db():
    """Get database instance."""
    if db is None:
        raise Exception("Database not connected")
    return db


def init_indexes():
    """Initialize database indexes."""
    if db is not None:
        users = db['users']
        alerts = db['alerts']
        alert_videos = db['alert_videos']

        users.create_index('email', unique=True)
        alerts.create_index([('timestamp', -1)])
        alerts.create_index([('camera_id', 1), ('alert_type', 1)])
        alerts.create_index([('user_email', 1), ('timestamp', -1)])
        alerts.create_index([('image_public_id', 1)])
        alerts.create_index([('video_public_id', 1)])
        alert_videos.create_index([('created_at', -1)])
        alert_videos.create_index([('camera_id', 1)])
        alert_videos.create_index([('user_email', 1), ('created_at', -1)])
        alert_videos.create_index([('video_public_id', 1)])

        print("Database indexes initialized")
