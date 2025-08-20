import json

MOVIES_FILE = "movies_data.json"

def get_movies():
    """ Returns a list of dictionaries that contains the movies information in the database. """
    with open(MOVIES_FILE, "r") as fileobj:
        movies = json.loads(fileobj.read())
        return movies


def save_movies(movies):
    """ Gets all your movies as an argument and saves them to the JSON file. """
    with open(MOVIES_FILE, "w") as fileobj:
        fileobj.write(json.dumps(movies))


def add_movie(title, year, rating):
    """
    Adds a movie to the movies database.
    Loads the information from the JSON file, add the movie,
    and saves it. The function doesn't need to validate the input.
    """
    movies = get_movies()
    new_movie = {"title": title, "year": year, "rating": rating}
    movies.append(new_movie)
    save_movies(movies)
    print(f"Movie {new_movie['title']} successfully added")



def delete_movie(movie):
    """
    Deletes a movie from the movies database.
    Loads the information from the JSON file, deletes the movie,
    and saves it. The function doesn't need to validate the input.
    """
    movies = get_movies()
    movies.remove(movie)
    save_movies(movies)
    print(f"Movie '{movie['title']}' successfully deleted")


def update_movie(title, rating):
    """
    Updates a movie from the movies database.
    Loads the information from the JSON file, updates the movie,
    and saves it. The function doesn't need to validate the input.
    """
    movies = get_movies()
    for movie in movies:
        if movie['title'] == title:
            movie['rating'] = rating
    save_movies(movies)
    print(f"Movie '{title}' successfully updated")
