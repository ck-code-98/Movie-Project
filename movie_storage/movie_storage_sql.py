from sqlalchemy import create_engine, text
from rapidfuzz import fuzz
from dotenv import load_dotenv
import requests
import os

# Get API Key
load_dotenv(dotenv_path="config/.env")
API_KEY = os.getenv("API_KEY")

# Define Database URL
DB_URL_SQL = "sqlite:///data/movies.db"
API_URL_BASE = "http://www.omdbapi.com/"

# Create the engine / Access database
engine = create_engine(DB_URL_SQL, echo=False)

# Create the movies table
with engine.begin() as connection:
    connection.execute(text("""
        CREATE TABLE IF NOT EXISTS movies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT UNIQUE NOT NULL,
            year INTEGER NOT NULL,
            rating REAL NOT NULL,
            poster_url TEXT
        )
"""))


def get_request_from_api(movie_title):
    """Returns data from the API based on movie title as input"""
    try:
        response = requests.get(API_URL_BASE, params={"apikey": API_KEY, "t": movie_title.lower()})
        data = response.json()
        return data['Title'], data['Year'], data['imdbRating'], data['Poster']
    except requests.exceptions.RequestException:
        print("Network error: Failed to establish a connection!")
        return None
    except (KeyError, ValueError):
        print("Movie not found!")
        return None


def title_exists(title):
    """ Returns True if movie already exists in the database """
    with engine.begin() as connection:
        is_title_in_db = connection.execute(text("SELECT 1 FROM movies WHERE LOWER(title) = :t LIMIT 1"),
                                 {"t": title.lower()}).fetchone()
    return is_title_in_db is not None


def find_similar_title(title, threshold = 70):
    """Returns dictionary for best matching movie title, otherwise returns None"""
    needle = title.strip().lower()
    with engine.begin() as connection:
        rows = connection.execute(text("SELECT id, title, year, rating FROM movies")).fetchall()

    best_row = None
    best_score = -1
    for row in rows:
        score = fuzz.token_set_ratio(needle, row.title.lower())
        if score > best_score:
            best_row, best_score = row, score

    if best_row and best_score >= threshold:
        return {
            "id": best_row.id,
            "title": best_row.title,
            "year": best_row.year,
            "rating": best_row.rating,
        }
    return None


def list_movies():
    """Retrieve all movies from the database."""
    with engine.begin() as connection:
        result = connection.execute(text("SELECT title, year, rating, poster_url FROM movies"))

    return [dict(row) for row in result.mappings().all()]


def add_movie(movie_title):
    """Add a new movie to the database."""
    with engine.begin() as connection:
        title, year, rating, poster_url = get_request_from_api(movie_title)
        connection.execute(text("INSERT INTO movies (title, year, rating, poster_url) VALUES (:title, :year, :rating, :poster_url)"),
                           {"title": title, "year": year, "rating": rating, "poster_url": poster_url})


def delete_movie(title):
    """Delete a movie from the database."""
    with engine.begin() as connection:
        result = connection.execute(text("SELECT id, title FROM movies WHERE LOWER(title) = :title"),
        {"title": title.lower()}).fetchone()
        if not result:
            raise ValueError(f"Movie '{title}' not found!")
        connection.execute(text("DELETE FROM movies WHERE id = :id"),{"id": result.id})


def update_movie(title, rating):
    """Update a movie's rating in the database."""
    with engine.begin() as connection:
        result = connection.execute(text("SELECT id, title FROM movies WHERE LOWER(title) = :title"),
        {"title": title.lower()}).fetchone()
        connection.execute(text("UPDATE movies SET rating = :rating WHERE id = :id"),{"rating": rating, "id": result.id})
