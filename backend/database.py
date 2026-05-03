import os
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

# MongoDB connection
MONGODB_URI = os.getenv('MONGODB_URI', 'mongodb://localhost:27017')
DATABASE_NAME = 'security_system'

try:
    client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
    # Verify connection
    client.admin.command('ping')
    db = client[DATABASE_NAME]
    print(f"✓ Connected to MongoDB at {MONGODB_URI}")
except ConnectionFailure:
    print(f"✗ Failed to connect to MongoDB at {MONGODB_URI}")
    print("Make sure MongoDB is running. For local development, you can start it with: mongod")
    db = None

def get_db():
    """Get database instance"""
    if db is None:
        raise Exception("Database not connected")
    return db

def init_indexes():
    """Initialize database indexes"""
    if db is not None:
        users = db['users']
        users.create_index('email', unique=True)
        print("✓ Database indexes initialized")
