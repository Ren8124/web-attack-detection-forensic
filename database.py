# from pymongo import MongoClient

# def get_db():
#     client = MongoClient("mongodb://root:RootPassword123!@127.0.0.1:27017/")
#     db = client["web_forensics"]
#     return db
from pymongo import MongoClient

def get_db():
    client = MongoClient("mongodb://localhost:27017/")
    db = client["web_forensics"]
    return db

# Get forensic logs collection
db = get_db()
forensic_logs_collection = db["forensic_logs"]
