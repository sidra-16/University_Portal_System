from pymongo import MongoClient
from datetime import datetime

def get_mongo_db():
    client = MongoClient("mongodb://localhost:27017/")
    return client["UniversityPortalDB"]

def log_activity(user_id, action, details=""):
    """Global helper to log any action to MongoDB"""
    try:
        db = get_mongo_db()
        log_entry = {
            "user_id": user_id,
            "action": action,
            "details": details,
            "timestamp": datetime.now()
        }
        db.activity_logs.insert_one(log_entry)
    except Exception as e:
        print(f"Mongo Logging Error: {e}")

def add_notification(user_id, message):
    """Global helper to send a notification via MongoDB"""
    try:
        db = get_mongo_db()
        notification = {
            "student_id": int(user_id),   # Must be 'int' to pass validation
            "message": str(message)[:200], # Enforces max length: 200
            "priority": 3,                # Required: Must be between 1-5
            "is_read": False,
            "created_at": datetime.now()
        }
        db.notifications.insert_one(notification)
    except Exception as e:
        # This will catch and print the Error 121 if validation fails
        print(f"Mongo Notification Error: {e}")