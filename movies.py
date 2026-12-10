import os
import random
import statistics
import sys
from datetime import date, datetime
from difflib import SequenceMatcher

import matplotlib.pyplot as plt

import movie_storage

# Input limits
MIN_RATING = 1
MAX_RATING = 10
FIRST_MOVIE_EVER_YEAR = 1888  # Roundhay Garden Scene (1888) by Louis Le Prince
CURRENT_YEAR = date.today().year

# Histogram Path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
HISTOGRAMS_DIR = os.path.join(PROJECT_ROOT, "histograms")


# Search
FUZZY_SEARCH_THRESHOLD = 0.3

# Terminal colors (256-color palette)
COLOR_START = "\033[38;5;"  # ANSI: start of a text color code
INPUT_COLOR = f"{COLOR_START}63m"
OUTPUT_COLOR = f"{COLOR_START}63m"
ERROR_COLOR = f"{COLOR_START}203m"
MENU_COLORS = [
    "220m",
    "214m",
    "208m",
    "202m",
    "203m",
    "204m",
    "205m",
    "206m",
    "207m",
    "171m",
    "135m",
    "99m",
    "63m"
]

RESET = "\033[0m"


# --- Input and output helpers ---


def colored_input(prompt):
    """Show prompt in OUTPUT_COLOR and the typed text in INPUT_COLOR."""
    answer = input(f"{OUTPUT_COLOR}{prompt}{INPUT_COLOR}")
    print(RESET, end="")
    return answer


def print_error(message):
    """Print an error message in ERROR_COLOR."""
    print(f"{ERROR_COLOR}{message}{RESET}")


def print_movie(movie, details, width):
    """Print one movie as a table row with year and rating."""
    print(f"{movie:<{width}}  {details['year']}  {details['rating']:>4}")


def get_choice(prompt, valid_answers):
    """Ask prompt until valid answer is entered."""
    while True:
        answer = colored_input(prompt)
        is_valid = answer.lower() in valid_answers
        if is_valid:
            return answer.lower()
        print_error(f"Please enter one of: {', '.join(valid_answers)}")

def get_text(prompt):
    """Ask prompt until answer is not blank."""
    while True:
        answer = colored_input(prompt).strip()
        if answer:
            return answer
        print_error("Sorry, this can't be empty.")


def get_number(prompt, valid_answers, default=None):
    """Ask prompt until valid number is entered."""
    while True:
        answer = colored_input(prompt)
        valid_type, min_value, max_value = valid_answers
        if not answer:
            if default is not None:
                return default
            print_error("Please enter a number.")
            continue
        try:
            number = valid_type(answer)
            if min_value <= number <= max_value:
                return number
            print_error(f"Sorry, {answer} is not in the range.")
        except ValueError:
            print_error(f"Sorry, {answer} is not a valid number.")


# --- Data helpers ---


def database_is_empty(movies):
    """Check if the database is empty."""
    if not movies:
        print_error("Sorry, the database is empty.")
        return True
    return False


def get_ratings(movies):
    """Return a list of all movie ratings."""
    ratings = []
    for details in movies.values():
        ratings.append(details["rating"])
    return ratings


def find_movie(movies, title):
    """Return the stored title matching title (any case), or None."""
    for movie in movies:
        if movie.lower() == title.lower():
            return movie
    return None


# --- Follow-up questions ---


def redirect_to_list_movies():
    """Ask whether to list all movies and try again."""
    wants_redirect_to_list_movies = get_choice(
        "Do you want to list all movies and try again? (Y/N) ",
        ("y", "n"))
    return wants_redirect_to_list_movies == "y"


def redirect_to_update_movie(movie=None):
    """Ask whether to update the movie instead and do it on yes."""
    wants_redirect_to_update_movie = get_choice(
        "Do you want to update the movie instead? (Y/N) ",
        ("y", "n"))
    if wants_redirect_to_update_movie == "y":
        update_movie(movie)


def redirect_to_add_movie(movie=None):
    """Ask whether to add the movie instead and do it on yes."""
    wants_redirect_to_add_movie = get_choice(
        "Do you want to add the movie instead? (Y/N) ",
        ("y", "n"))
    if wants_redirect_to_add_movie == "y":
        add_movie(movie)


# --- Menu commands (in menu order) ---


def exit_menu():
    """Exit the program."""
    print("Bye!")
    sys.exit()


def list_movies():
    """Print the number of movies and each movie with year and rating."""
    movies = movie_storage.get_movies()
    if database_is_empty(movies):
        return
    print(f"{len(movies)} movies in total\n")
    width = max(len(movie) for movie in movies)
    for movie, details in movies.items():
        print_movie(movie, details, width)


def add_movie(new_movie=None):
    """Ask for a movie name, year and rating and add it to the database."""
    if not new_movie:
        new_movie = get_text("Please enter the movie you want to add: ")
    stored_title = find_movie(movie_storage.get_movies(), new_movie)
    if stored_title:
        print(f"Great news! {stored_title} is already in the database!")
        redirect_to_update_movie(stored_title)
        return
    new_year = get_number(
        "Please enter the year of your movie: ",
        (int, FIRST_MOVIE_EVER_YEAR, CURRENT_YEAR))
    new_rating = get_number(
        f"What's your rating from {MIN_RATING}-{MAX_RATING}? ",
        (float, MIN_RATING, MAX_RATING))
    movie_storage.add_movie(new_movie, new_year, new_rating)
    print(f"\n{new_movie} ({new_year}) : {new_rating} "
          f"has been added to the database.")


def delete_movie():
    """Ask for a movie name and delete it from the database."""
    movies = movie_storage.get_movies()
    while True:
        movie_to_delete = get_text("Movie to delete: ")
        stored_title = find_movie(movies, movie_to_delete)
        if stored_title:
            movie_storage.delete_movie(stored_title)
            print(f"\n{stored_title} has been deleted.")
            return
        print_error(f"Sorry, {movie_to_delete} is not in the database.")
        if not redirect_to_list_movies():
            return
        print()
        list_movies()
        print()


def update_movie(movie_to_update=None):
    """Ask for a movie name and updated rating and update it."""
    movies = movie_storage.get_movies()
    if not movie_to_update:
        movie_to_update = get_text("Movie to update: ")
    stored_title = find_movie(movies, movie_to_update)
    if stored_title:
        movie_to_update = stored_title
        print(f"\nUpdating: "
              f"\n{movie_to_update} : {movies[movie_to_update]['rating']}")
        update_rating = get_number(
            f"New rating for {movie_to_update} "
            f"({MIN_RATING}-{MAX_RATING})? ",
            (float, MIN_RATING, MAX_RATING))
        movie_storage.update_movie(movie_to_update, update_rating)
        print(f"\n{movie_to_update} : {update_rating} has been updated.")
    else:
        print_error(f"Sorry, {movie_to_update} is not in the database.")
        redirect_to_add_movie(movie_to_update)


def stats():
    """Print average, median, best and worst ratings and their movie names."""
    movies = movie_storage.get_movies()
    if database_is_empty(movies):
        return
    ratings = get_ratings(movies)

    results = {
        "Average rating": sum(ratings) / len(ratings),
        "Median rating": statistics.median(ratings),
    }

    for stat, result in results.items():
        print(f"{stat + ':':<18}{result:.1f}")

    best_rating = max(ratings)
    for movie, details in movies.items():
        if details["rating"] == best_rating:
            print(f"{'Best movie(s):':<18}{movie}, {details['rating']}")

    worst_rating = min(ratings)
    for movie, details in movies.items():
        if details["rating"] == worst_rating:
            print(f"{'Worst movie(s):':<18}{movie}, {details['rating']}")


def get_random_movie():
    """Print a random movie and its rating from the database."""
    movies = movie_storage.get_movies()
    if database_is_empty(movies):
        return
    random_movie = random.choice(list(movies))
    print(
        f"Your movie for tonight: {random_movie}, "
        f"it's rated {movies[random_movie]['rating']}")


def search_movie():
    """Ask for a query and print all matching movies and their rating."""
    movies = movie_storage.get_movies()
    if database_is_empty(movies):
        return
    query_input = get_text("Enter part of the movie's name: ")
    query = query_input.lower()
    print()
    found = False

    width = max(len(movie) for movie in movies)
    for movie, details in movies.items():
        if query in movie.lower():
            print_movie(movie, details, width)
            found = True

    if not found:
        fuzzy_results = []
        for movie in movies:
            similarity = SequenceMatcher(None, query, movie.lower()).ratio()
            if similarity >= FUZZY_SEARCH_THRESHOLD:
                fuzzy_results.append(movie)

        if fuzzy_results:
            print_error(
                f'The movie "{query_input}" does not exist. Did you mean:')
            width = max(len(movie) for movie in fuzzy_results)
            for movie in fuzzy_results:
                print_movie(movie, movies[movie], width)
        else:
            print_error(f'The movie "{query_input}" does not exist.')


def movies_sorted_by_rating():
    """Print all movies and their rating in descending order by the rating."""
    movies = movie_storage.get_movies()
    if database_is_empty(movies):
        return
    movies_by_rating = []
    for movie, details in movies.items():
        movies_by_rating.append((details["rating"], movie))
    movies_by_rating.sort(reverse=True)
    width = max(len(movie) for movie in movies)
    for _, movie in movies_by_rating:
        print_movie(movie, movies[movie], width)


def movies_sorted_by_year():
    """Print all movies, ratings sorted by year in the chosen order."""
    movies = movie_storage.get_movies()
    if database_is_empty(movies):
        return
    answer = get_choice(
        "Do you want the latest movies first? (Y/N): ", ("y", "n"))
    latest_first = answer == "y"
    movies_by_year = []
    for movie, details in movies.items():
        movies_by_year.append((details["year"], movie))
    movies_by_year.sort(reverse=latest_first)
    print()
    width = max(len(movie) for movie in movies)
    for _, movie in movies_by_year:
        print_movie(movie, movies[movie], width)


def filter_movies():
    """Ask for minimum rating and range of years then print matching movies."""
    movies = movie_storage.get_movies()
    if database_is_empty(movies):
        return
    min_rating = get_number(
        "Enter minimum rating (or leave blank): ",
        (float, MIN_RATING, MAX_RATING),
        default=MIN_RATING)
    start_year = get_number(
        "Enter start year (or leave blank): ",
        (int, FIRST_MOVIE_EVER_YEAR, CURRENT_YEAR),
        default=FIRST_MOVIE_EVER_YEAR)
    end_year = get_number(
        "Enter end year (or leave blank): ",
        (int, FIRST_MOVIE_EVER_YEAR, CURRENT_YEAR),
        default=CURRENT_YEAR)
    width = max(len(movie) for movie in movies)
    print("\nFiltered Movies:")
    found = False
    for movie, details in movies.items():
        if (start_year <= details["year"] <= end_year
                and min_rating <= details["rating"]):
            print_movie(movie, details, width)
            found = True
    if not found:
        print_error("Couldn't find any matching movies!")


def create_rating_histogram():
    """Ask for filename and save rating histogram to it in HISTOGRAMS_DIR."""
    movies = movie_storage.get_movies()
    timestamp = datetime.now().strftime('%y-%m-%d_%H-%M-%S')
    filename = (
        colored_input("Save histogram as (leave blank for a timestamp name): ")
        or f"histogram_{timestamp}") + ".png"
    ratings = get_ratings(movies)
    plt.hist(ratings, bins=range(1, 12))
    plt.xlabel("Rating")
    plt.ylabel("Number of movies")
    plt.title("Rating histogram")
    os.makedirs(HISTOGRAMS_DIR, exist_ok=True)
    try:
        plt.savefig(os.path.join(HISTOGRAMS_DIR, filename))
    except OSError:
        filename = f"histogram_{timestamp}.png"
        print_error(f"Invalid filename, saved as {filename} instead.")
        plt.savefig(os.path.join(HISTOGRAMS_DIR, filename))
    plt.close()


# --- Menu and main loop ---


def print_menu():
    """Print the main menu in gradient colors."""
    menu_lines = [
        "Menu:",
        " 0. Exit",
        " 1. List movies",
        " 2. Add movie",
        " 3. Delete movie",
        " 4. Update movie",
        " 5. Stats",
        " 6. Random movie",
        " 7. Search movie",
        " 8. Movies sorted by rating",
        " 9. Movies sorted by year",
        "10. Filter movies",
        "11. Create rating histogram",
    ]
    for index, line in enumerate(menu_lines):
        color = MENU_COLORS[index * len(MENU_COLORS) // len(menu_lines)]
        print(f"{COLOR_START}{color}{line}{RESET}")
    print()


def main():
    """Run the movie database loop."""
    print("\n********** My Movies Database **********")

    dispatch = {
        "0": exit_menu,
        "1": list_movies,
        "2": add_movie,
        "3": delete_movie,
        "4": update_movie,
        "5": stats,
        "6": get_random_movie,
        "7": search_movie,
        "8": movies_sorted_by_rating,
        "9": movies_sorted_by_year,
        "10": filter_movies,
        "11": create_rating_histogram,
    }

    while True:
        print_menu()
        choice = colored_input("Enter choice (0-11): ")
        print()
        if choice in dispatch:
            dispatch[choice]()
        else:
            print_error("Please try again.")
        colored_input("\nPress Enter to continue\n")


if __name__ == "__main__":
    main()
