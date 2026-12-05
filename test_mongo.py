import os
import certifi
from pymongo import MongoClient


uri = os.environ.get("MONGO_URI")


client = MongoClient(
    uri,
    tlsCAFile=certifi.where(),
    serverSelectionTimeoutMS=15000
)


try:
    client.admin.command("ping")
    print("MongoDB connected successfully!")
except Exception as e:
    print("Connection failed:", e)
finally:
    client.close()