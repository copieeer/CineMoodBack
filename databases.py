from pymongo import MongoClient
import os



client = MongoClient(f"mongodb://{MONGO_HOST}:{MONGO_PORT}/")
db = client[MONGO_DB]

users_collection = db["users"]
movies_collection = db["movies"]
genres_collection = db["genres"]
watch_history_collection = db["watch_history"]
watch_list_collection = db["watch_list"]
ratings_collection = db["ratings"]
ai_recommendations_collection = db["ai_recommendations"]
