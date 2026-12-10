import json
import os


# Paths
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
MOVIES_STORAGE_PATH = os.path.join(PROJECT_ROOT, "data", "movies_storage.json")


def get_movies():
    """Load the movies stored in MOVIES_STORAGE_PATH JSON file."""
    with open(MOVIES_STORAGE_PATH) as json_file:
        movies = json.load(json_file)
        return movies


def save_movies(movies):
    """Save the movies to the JSON file at MOVIES_STORAGE_PATH."""
    # Write to a temporary file first, then replace the real file in one step.
    # If the program crashes while writing, movies_storage.json stays intact.
    temp_path = MOVIES_STORAGE_PATH + ".temp"
    with open(temp_path, "w") as movies_storage_file:
        json.dump(movies, movies_storage_file, indent=4)
    os.replace(temp_path, MOVIES_STORAGE_PATH)


def add_movie(new_movie, new_year, new_rating):
    """Add a movie to the JSON storage."""
    movies = get_movies()
    movies[new_movie] = {"year": new_year, "rating": new_rating}
    save_movies(movies)


def delete_movie(movie_to_delete):
    """Delete a movie from the JSON storage."""
    movies = get_movies()
    del movies[movie_to_delete]
    save_movies(movies)


def update_movie(movie_to_update, update_rating):
    """Update a movie in the JSON storage."""
    movies = get_movies()
    movies[movie_to_update]["rating"] = update_rating
    save_movies(movies)
