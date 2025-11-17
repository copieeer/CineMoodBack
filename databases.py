from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()

MONGO_HOST = os.getenv("MONGO_HOST")
MONGO_PORT = int(os.getenv("MONGO_PORT"))
MONGO_DB = os.getenv("MONGO_DB")

client = MongoClient(f"mongodb://{MONGO_HOST}:{MONGO_PORT}/")
db = client[MONGO_DB]

users_collection = db["users"]
movies_collection = db["movies"]
genres_collection = db["genres"]
watch_history_collection = db["watch_history"]
watch_list_collection = db["watch_list"]
ratings_collection = db["ratings"]
ai_recommendations_collection = db["ai_recommendations"]
