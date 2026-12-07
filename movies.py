import random
import statistics
from difflib import SequenceMatcher

import matplotlib.pyplot as plt

THRESHOLD = 0.3
MENU_COLORS = [214, 208, 202, 203, 204, 205, 206, 207, 171, 135]
INPUT_COLOR = '\033[38;5;129m'
ERROR_COLOR = '\033[38;5;203m'
RESET = '\033[0m'

# I reformatted the code in PyCharm since PEP 8 requires 4 spaces
# for indentation, and Codio won't let me change it (the editor
# preference is set to 2 and read-only).

movies = {
    "The Shawshank Redemption": 9.5,
    "Pulp Fiction": 8.8,
    "The Room": 3.6,
    "The Godfather": 9.2,
    "The Godfather: Part II": 9.0,
    "The Dark Knight": 9.0,
    "12 Angry Men": 8.9,
    "Everything Everywhere All At Once": 8.9,
    "Forrest Gump": 8.8,
    "Star Wars: Episode V": 8.7
}


def colored_input(prompt):
    """Ask for input and show the typed text in INPUT_COLOR."""
    answer = input(f'{prompt}{INPUT_COLOR}')
    print(RESET, end='')
    return answer


def print_error(message):
    """Print an error message in ERROR_COLOR."""
    print(f'{ERROR_COLOR}{message}{RESET}')


def list_movies(movies):
    """Print the total count of movies, all movie names and their rating."""
    print(f'\n{len(movies)} movies in total')
    for movie, rating in movies.items():
        print(f'{movie}, {rating}')


def add_movie(movies):
    """Ask for a movie name and rating and add it to the database."""
    new_movie = colored_input('\nPlease enter the movie you want to add: ')
    new_rating = float(colored_input('What\'s your rating from 1-10? '))
    movies[new_movie] = new_rating


def delete_movie(movies):
    """Ask for a movie name and delete it from the database."""
    movie_to_delete = colored_input('\nMovie to delete: ')
    if movie_to_delete in movies:
        del movies[movie_to_delete]
    else:
        print_error(f'\nSorry, {movie_to_delete} is not in the database.')


def update_movie(movies):
    """Ask for a movie name and updated rating and update it."""
    movie_to_update = colored_input('\nMovie to update: ')
    if movie_to_update in movies:
        update_rating = float(colored_input('\nNew rating (1-10)? '))
        movies[movie_to_update] = update_rating
    else:
        print_error(f'\nSorry, {movie_to_update} is not in the database.')


def stats(movies):
    """Print average, median, best and worst ratings and their movie names."""
    print()
    ratings = movies.values()

    results = {
        'Average rating': sum(ratings) / len(ratings),
        'Median rating': statistics.median(ratings),
    }

    for stat, result in results.items():
        print(f'{stat + ":":<18}{result}')

    best_rating = max(ratings)
    for movie, rating in movies.items():
        if rating == best_rating:
            print(f'{"Best movie(s):":<18}{movie}, {rating}')

    worst_rating = min(ratings)
    for movie, rating in movies.items():
        if rating == worst_rating:
            print(f'{"Worst movie(s):":<18}{movie}, {rating}')


def get_random_movie(movies):
    """Print a random movie and its rating from the database."""
    random_movie = random.choice(list(movies))
    print(f'\nYour movie for tonight: {random_movie}, '
          f'it\'s rated {movies[random_movie]}')


def search_movie(movies):
    """Ask for a query and print all matching movies and their rating."""
    query_input = colored_input('\nEnter part of the movie\'s name: ')
    query = query_input.lower()
    print()
    found = False

    for movie in movies:
        if query in movie.lower():
            print(f'{movie}, {movies[movie]}')
            found = True

    if not found:
        fuzzy_results = []
        for movie in movies:
            similarity = SequenceMatcher(None, query, movie.lower()).ratio()
            if similarity >= THRESHOLD:
                fuzzy_results.append(movie)

        if fuzzy_results:
            print_error(f'The movie "{query_input}" does not exist. '
                        f'Did you mean:')
            for movie in fuzzy_results:
                print(movie)

        else:
            print_error(f'The movie "{query_input}" does not exist.')


def movies_sorted_by_rating(movies):
    """Print all movies and their rating in descending order by the rating."""
    print()
    movies_by_rating = []
    for movie, rating in movies.items():
        movies_by_rating.append((rating, movie))
    movies_by_rating.sort(reverse=True)
    for rating, movie in movies_by_rating:
        print(f'{movie}, {rating}')


def create_rating_histogram(movies):
    """Ask for filename and save rating histogram to it."""
    print()
    filename = (colored_input('Save histogram as (default: histogram.png): ')
                or 'histogram.png')
    ratings = list(movies.values())
    plt.hist(ratings, bins=range(1, 12))
    plt.xlabel('Rating')
    plt.ylabel('Number of movies')
    plt.title('Rating histogram')
    plt.savefig(filename)
    plt.close()


def print_menu():
    """Print the main menu in gradient colors."""
    menu_lines = [
        'Menu:',
        '1. List movies',
        '2. Add movie',
        '3. Delete movie',
        '4. Update movie',
        '5. Stats',
        '6. Random movie',
        '7. Search movie',
        '8. Movies sorted by rating',
        '9. Create rating histogram',
    ]
    print()
    for i in range(len(menu_lines)):
        print(f'\033[38;5;{MENU_COLORS[i]}m{menu_lines[i]}{RESET}')
    print()


def main():
    """Run the movie database loop."""
    print('\n********** My Movies Database **********')

    dispatch = {
        '1': list_movies,
        '2': add_movie,
        '3': delete_movie,
        '4': update_movie,
        '5': stats,
        '6': get_random_movie,
        '7': search_movie,
        '8': movies_sorted_by_rating,
        '9': create_rating_histogram
    }

    while True:
        print_menu()
        choice = colored_input('Enter choice (1-9): ')
        if choice in dispatch:
            dispatch[choice](movies)
        else:
            print_error('Please try again.')
        colored_input('\nPress Enter to continue')


if __name__ == "__main__":
    main()
