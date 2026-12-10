import os
import random
import statistics
import sys
from difflib import SequenceMatcher
import json
from datetime import date

import matplotlib.pyplot as plt


PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
MOVIES_STORAGE_PATH = os.path.join(PROJECT_ROOT, 'data', 'movies_storage.json')

FUZZY_SEARCH_THRESHOLD = 0.3

# Terminal colors (256-color palette)
COLOR_START = '\033[38;5;'  # ANSI: start of a text color code
MENU_COLORS = [
    '220m',
    '214m',
    '208m',
    '202m',
    '203m',
    '204m',
    '205m',
    '206m',
    '207m',
    '171m',
    '135m',
    '99m',
    '63m',
]
INPUT_COLOR = f'{COLOR_START}129m'
ERROR_COLOR = f'{COLOR_START}203m'
RESET = '\033[0m'

FIRST_MOVIE_EVER_YEAR = 1888
CURRENT_YEAR = date.today().year

MIN_RATING = 1
MAX_RATING = 10


def colored_input(prompt):
    """Ask for input and show the typed text in INPUT_COLOR."""
    answer = input(f'{prompt}{INPUT_COLOR}')
    print(RESET, end='')
    return answer


def print_error(message):
    """Print an error message in ERROR_COLOR."""
    print(f'{ERROR_COLOR}{message}{RESET}')


def get_choice(prompt, valid_answers):
    """Ask prompt until valid answer is entered."""
    while True:
        answer = colored_input(prompt)
        is_valid = answer.lower() in valid_answers
        if is_valid:
            return answer.lower()


def get_number(prompt, valid_answers, default=None):
    """Ask prompt until valid number is entered."""
    while True:
        answer = colored_input(prompt)
        valid_type, min_value, max_value = valid_answers
        if not answer:
            if default is not None:
                return default
            print_error('\nPlease enter a number.')
            continue
        try:
            number = valid_type(answer)
            if min_value <= number <= max_value:
                return number
            print_error(f'\nSorry, {answer} is not in the range.')
        except ValueError:
            print_error(f'\nSorry, {answer} is not a valid number.')


def database_is_empty(movies):
    """Check if the database is empty."""
    print()
    if not movies:
        print_error('\nSorry, Database is empty.')
        return True
    return False


def load_movies():
    """Load the movies stored in MOVIES_STORAGE_PATH JSON file."""
    with open(MOVIES_STORAGE_PATH) as json_file:
        movies = json.load(json_file)
        return movies


def save_movies(movies):
    """Save the movies to the JSON file at MOVIES_STORAGE_PATH."""
    # Write to a temporary file first, then replace the real file in one step.
    # If the program crashes while writing, movies_storage.json stays intact.
    temp_path = MOVIES_STORAGE_PATH + '.temp'
    with open(temp_path, 'w') as movies_storage_file:
        json.dump(movies, movies_storage_file, indent=4)
    os.replace(temp_path, MOVIES_STORAGE_PATH)


def get_ratings(movies):
    """Return a list of all movie ratings."""
    ratings = []
    for details in movies.values():
        ratings.append(details['rating'])
    return ratings


def list_movies(movies):
    """Print the number of movies and each movie with year and rating."""
    print(f'\n{len(movies)} movies in total\n')
    for movie, details in movies.items():
        print(f'{movie} ({details["year"]}): {details["rating"]}')


def add_movie(movies):
    """Ask for a movie name and rating and add it to the database."""
    new_movie = colored_input('\nPlease enter the movie you want to add: ')
    new_rating = get_number(
        f'What\'s your rating from {MIN_RATING}-{MAX_RATING}? ',
        (float, MIN_RATING, MAX_RATING),
    )
    new_year = get_number(
        'Please enter the year of your movie: ',
        (int, FIRST_MOVIE_EVER_YEAR, CURRENT_YEAR),
    )
    movies[new_movie] = {'year': new_year, 'rating': new_rating}
    save_movies(movies)


def delete_movie(movies):
    """Ask for a movie name and delete it from the database."""
    movie_to_delete = colored_input('\nMovie to delete: ')
    if movie_to_delete in movies:
        del movies[movie_to_delete]
        save_movies(movies)
    else:
        print_error(f'\nSorry, {movie_to_delete} is not in the database.')


def update_movie(movies):
    """Ask for a movie name and updated rating and update it."""
    movie_to_update = colored_input('Movie to update: ')
    if movie_to_update in movies:
        update_rating = get_number(
            f'\nNew rating ({MIN_RATING}-{MAX_RATING})? ',
            (float, MIN_RATING, MAX_RATING),
        )
        movies[movie_to_update]['rating'] = update_rating
        save_movies(movies)
    else:
        print_error(f'\nSorry, {movie_to_update} is not in the database.')


def stats(movies):
    """Print average, median, best and worst ratings and their movie names."""
    print()
    if database_is_empty(movies):
        return
    ratings = get_ratings(movies)

    results = {
        'Average rating': sum(ratings) / len(ratings),
        'Median rating': statistics.median(ratings),
    }

    for stat, result in results.items():
        print(f'{stat + ":":<18}{result}')

    best_rating = max(ratings)
    for movie, details in movies.items():
        if details['rating'] == best_rating:
            print(f'{"Best movie(s):":<18}{movie}, {details["rating"]}')

    worst_rating = min(ratings)
    for movie, details in movies.items():
        if details['rating'] == worst_rating:
            print(f'{"Worst movie(s):":<18}{movie}, {details["rating"]}')


def get_random_movie(movies):
    """Print a random movie and its rating from the database."""
    if database_is_empty(movies):
        return
    random_movie = random.choice(list(movies))
    print(
        f'Your movie for tonight: {random_movie}, '
        f'it\'s rated {movies[random_movie]["rating"]}'
    )


def search_movie(movies):
    """Ask for a query and print all matching movies and their rating."""
    query_input = colored_input('\nEnter part of the movie\'s name: ')
    query = query_input.lower()
    print()
    found = False

    for movie, details in movies.items():
        if query in movie.lower():
            print(f'{movie}, {details["rating"]}')
            found = True

    if not found:
        fuzzy_results = []
        for movie, details in movies.items():
            similarity = SequenceMatcher(None, query, movie.lower()).ratio()
            if similarity >= FUZZY_SEARCH_THRESHOLD:
                fuzzy_results.append(movie)

        if fuzzy_results:
            print_error(
                f'The movie "{query_input}" does not exist. Did you mean:'
            )
            for movie in fuzzy_results:
                print(movie)

        else:
            print_error(f'The movie "{query_input}" does not exist.')


def movies_sorted_by_rating(movies):
    """Print all movies and their rating in descending order by the rating."""
    print()
    if database_is_empty(movies):
        return
    movies_by_rating = []
    for movie, details in movies.items():
        movies_by_rating.append((details['rating'], movie))
    movies_by_rating.sort(reverse=True)
    for rating, movie in movies_by_rating:
        print(f'{movie}, {rating}')


def movies_sorted_by_year(movies):
    """Print all movies, ratings sorted by year in the chosen order."""
    print()
    if database_is_empty(movies):
        return
    answer = get_choice(
        '\nDo you want the latest movies first? (Y/N): ', ('y', 'n')
    )
    latest_first = answer == 'y'
    movies_by_year = []
    for movie, details in movies.items():
        movies_by_year.append((details['year'], movie))
    movies_by_year.sort(reverse=latest_first)
    for year, movie in movies_by_year:
        print(f'{movie}, {year}')


def filter_movies(movies):
    """Ask for minimum rating and range of years then print matching movies."""
    print()
    if database_is_empty(movies):
        return
    min_rating = get_number(
        'Enter minimum rating (leave blank for no minimum rating): ',
        (float, MIN_RATING, MAX_RATING),
        default=MIN_RATING,
    )
    start_year = get_number(
        'Enter start year (leave blank for no start year): ',
        (int, FIRST_MOVIE_EVER_YEAR, CURRENT_YEAR),
        default=FIRST_MOVIE_EVER_YEAR,
    )
    end_year = get_number(
        'Enter end year (leave blank for no end year): ',
        (int, FIRST_MOVIE_EVER_YEAR, CURRENT_YEAR),
        default=CURRENT_YEAR,
    )
    for movie, details in movies.items():
        if (
            start_year <= details['year'] <= end_year
            and min_rating <= details['rating']
        ):
            print(f'{movie}, {details["year"]}, {details["rating"]}')


def create_rating_histogram(movies):
    """Ask for filename and save rating histogram to it."""
    print()
    filename = (
        colored_input('Save histogram as (default: histogram.png): ')
        or 'histogram.png'
    )
    ratings = get_ratings(movies)
    plt.hist(ratings, bins=range(1, 12))
    plt.xlabel('Rating')
    plt.ylabel('Number of movies')
    plt.title('Rating histogram')
    plt.savefig(filename)
    plt.close()


def exit_menu(_):
    """Exit the program."""
    print('Bye!')
    sys.exit()


def print_menu():
    """Print the main menu in gradient colors."""
    menu_lines = [
        'Menu:',
        ' 0. Exit',
        ' 1. List movies',
        ' 2. Add movie',
        ' 3. Delete movie',
        ' 4. Update movie',
        ' 5. Stats',
        ' 6. Random movie',
        ' 7. Search movie',
        ' 8. Movies sorted by rating',
        ' 9. Movies sorted by year',
        '10. Filter movies',
        '11. Create rating histogram',
    ]
    for index, line in enumerate(menu_lines):
        color = MENU_COLORS[index * len(MENU_COLORS) // len(menu_lines)]
        print(f'{COLOR_START}{color}{line}{RESET}')
    print()


def main():
    """Run the movie database loop."""
    movies = load_movies()
    print('\n********** My Movies Database **********')

    dispatch = {
        '0': exit_menu,
        '1': list_movies,
        '2': add_movie,
        '3': delete_movie,
        '4': update_movie,
        '5': stats,
        '6': get_random_movie,
        '7': search_movie,
        '8': movies_sorted_by_rating,
        '9': movies_sorted_by_year,
        '10': filter_movies,
        '11': create_rating_histogram,
    }

    while True:
        print_menu()
        choice = colored_input('Enter choice (0-11): ')
        if choice in dispatch:
            dispatch[choice](movies)
        else:
            print_error('Please try again.')
        colored_input('\nPress Enter to continue')


if __name__ == '__main__':
    main()
