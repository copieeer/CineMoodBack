from fastapi import FastAPI, HTTPException
from databases import users_collection, movies_collection
from pydantic import BaseModel
from bson import ObjectId

app = FastAPI(title="Movie Streaming API")

class User(BaseModel):
    username: str
    email: str

class Movie(BaseModel):
    name: str
    year: int
    duration: int

@app.post("/users/")
def create_user(user: User):
    doc = user.dict()
    result = users_collection.insert_one(doc)
    return {"_id": str(result.inserted_id)}

@app.get("/users/")
def list_users():
    users = list(users_collection.find())
    for u in users:
        u["_id"] = str(u["_id"])
    return users

@app.post("/movies/")
def create_movie(movie: Movie):
    doc = movie.dict()
    result = movies_collection.insert_one(doc)
    return {"_id": str(result.inserted_id)}

@app.get("/movies/")
def list_movies():
    movies = list(movies_collection.find())
    for m in movies:
        m["_id"] = str(m["_id"])
    return movies

@app.get("/")
def root():
    return {"message": "Movie Streaming API is running!"}
