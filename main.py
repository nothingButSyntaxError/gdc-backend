from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import json
import requests
from pydantic import BaseModel
import sqlite3

conn = sqlite3.connect('films.db')
cursor = conn.cursor()
cursor.execute("""
    CREATE TABLE IF NOT EXISTS films (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        rating INTEGER NOT NULL
    )
""")
conn.commit()
conn.close()

class Film(BaseModel):
    title: str
    rating: int

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True, 
    allow_methods=["*"],  
    allow_headers=["*"],  
)

@app.get("/films")
async def get_films():
    data = requests.get("https://ghibliapi.vercel.app/films").text
    data_json = json.loads(data)
    conn = sqlite3.connect('films.db')
    cursor = conn.cursor()
    cursor.execute("SELECT title, rating FROM films")
    favorite_films = cursor.fetchall()
    conn.close()
    for film in favorite_films:
        data_json.append({
            "title": film[0],
            "rating": film[1]
        })
    return data_json

@app.post("/films")
async def add_film(film: Film):
    conn = sqlite3.connect('films.db')
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO films (title, rating) VALUES (?, ?)
    """, (film.title, film.rating))
    conn.commit()
    conn.close()
    return {
        "message": "Film added successfully",
        "film": film
    }