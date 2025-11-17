from databases import (
    users_collection,
    movies_collection,
    genres_collection,
    watch_history_collection,
    watch_list_collection,
    ratings_collection,
    ai_recommendations_collection
)
from datetime import datetime

genres_collection.delete_many({})  # очищаем перед вставкой
genres_docs = [
    {"name": "Action"},
    {"name": "Drama"},
    {"name": "Sci-Fi"}
]
genre_ids = genres_collection.insert_many(genres_docs).inserted_ids

movies_collection.delete_many({})
movies_doc = {
    "name": "Inception",
    "duration": 148,
    "year": 2010,
    "description": "A thief who steals corporate secrets through dream-sharing technology...",
    "video_url": "https://example.com/inception.mp4",
    "poster_url": "https://example.com/inception.jpg",
    "rating": 8.8,
    "genres": genre_ids
}
movie_id = movies_collection.insert_one(movies_doc).inserted_id

users_collection.delete_many({})
user_doc = {
    "username": "ertai",
    "email": "ertai@example.com",
    "password_hash": "hashed_password_here",
    "avatar_url": "https://example.com/avatar.jpg",
    "created_at": datetime.utcnow()
}
user_id = users_collection.insert_one(user_doc).inserted_id

watch_history_collection.delete_many({})
watch_history_collection.insert_one({
    "user_id": user_id,
    "movie_id": movie_id,
    "watched_at": datetime.utcnow()
})

watch_list_collection.delete_many({})
watch_list_collection.insert_one({
    "user_id": user_id,
    "movie_id": movie_id,
    "added_at": datetime.utcnow()
})

ratings_collection.delete_many({})
ratings_collection.insert_one({
    "user_id": user_id,
    "movie_id": movie_id,
    "rating": 9
})

ai_recommendations_collection.delete_many({})
ai_recommendations_collection.insert_one({
    "user_id": user_id,
    "recommended_movies": [
        {"movie_id": movie_id, "score": 0.95}
    ],
    "generated_at": datetime.utcnow()
})

print("✅ Test data inserted successfully!")
