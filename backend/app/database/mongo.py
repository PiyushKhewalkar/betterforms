from pymongo import MongoClient
from dotenv import load_dotenv
import os
import certifi

load_dotenv()

MONGO_URL = os.getenv("MONGO_URI")

# Use certifi for SSL/TLS certificates on macOS
client = MongoClient(MONGO_URL, tlsCAFile=certifi.where())
db = client["forms_db"]

def check_mongo_connection():
    try:
        client.admin.command("ping")
        print("✅ MongoDB connected successfully")
    except Exception as e:
        print("❌ MongoDB connection failed:", e)