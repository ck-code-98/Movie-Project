import sys
import random
import matplotlib.pyplot as mpl
from movie_storage import movie_storage_sql as storage


def enter_movie_name():
    """ Asks for movie title and makes sure it's not empty """
    try:
        title = input("Enter the name of the movie: ")
        if not title.strip():
            raise ValueError
        return title
    except ValueError:
        print("Movie title cannot be empty!")
        return enter_movie_name()


def enter_movie_rating():
    """ Asks for rating and makes sure it's a valid number """
    try:
        rating = float(input("Enter movie rating (0-10): "))
        if not 0 <= rating <= 10:
            raise ValueError
        return rating
    except ValueError:
        print("Rating must be a number from 0 to 10")
        return enter_movie_rating()


def enter_movie_year():
    """ Asks for a release year and makes sure it's a valid number """
    try:
        year = int(input("Enter the year of release: "))
        if not 0 <= year <= 2030:
            raise ValueError
        return year
    except ValueError:
        print("Release year must be a number from 0 to 2030!")
        return enter_movie_year()


def confirmed_alternative_title(movie):
    """ Asks user for confirmation of alternative titles in case of fuzzy matching """
    while True:
        response = input(f"Did you mean '{movie['title']}'? (Y / N) ")
        if response.lower() == "yes" or response.lower() == "y":
            return True
        elif response.lower() == "no" or response.lower() == "n":
            return False
        else:
            print("Invalid input. Please enter 'Y'/'yes' or 'N'/'no'!")


def order_asc_or_desc():
    """ Asks user in which order movies should be displayed """
    while True:
        asc_or_desc = input(f"Do you want to show the latest movies first or last? (F / L) ")
        if asc_or_desc.lower() == "first" or asc_or_desc.lower() == "f":
            return True
        elif asc_or_desc.lower() == "last" or asc_or_desc.lower() == "l":
            return False
        else:
            print("Invalid input. Please enter 'F'/'first' or 'L'/'last'!")


def filter_options_with_leave_blank_option(filter_criteria, expected_values):
    """ Asks user for filter values (rating, year) and handles empty input as no filter restriction """

    filter_value = input(f"Enter {filter_criteria} (leave blank for no {filter_criteria}): ")
    if len(filter_value) == 0:
        return False

    try:
        filter_value = float(filter_value)
        if filter_criteria == "minimum rating":
            if not 0 <= filter_value <= 10:
                raise ValueError
        if filter_criteria == "start year" or filter_criteria == "end year":
            if not 0 <= filter_value <= 2030:
                raise ValueError
    except ValueError:
        print(f"{filter_criteria} must be either empty or {expected_values}")
        return filter_options_with_leave_blank_option(filter_criteria, expected_values)

    return filter_value


def main_menu():
    """ Displays the main menu and asks user to choose one of the implemented functions """

    print("\n********** My Movies Database **********\n\n"
          "Menu:\n0. Exit\n1. List movies\n2. Add movie\n"
          "3. Delete movie\n4. Update movie\n5. Stats\n"
          "6. Random movie\n7. Search movie\n8. Movies sorted by rating\n"
          "9. Movies sorted by release\n10. Filter movies\n"
          "11. Create rating histogram\n12. Generate website\n")
    try:
        choice = int(input("Enter your choice (0-12): "))
    except ValueError:
        print("Invalid choice. Program expects a number from 0 to 11")
        choice = int(input("Enter your choice (0-12): "))
    return choice


def exit_application():
    """ Ends the program """
    print("Bye!")
    sys.exit()


def command_list_movies():
    """ Displays all movie titles, release years and ratings in the database """
    movies = storage.list_movies()
    print(f"\n{len(movies)} movies in total")
    for movie in movies:
        print(f"{movie['title']} ({movie['year']}): {movie['rating']}")


def command_add_movie():
    """ Adds a movie in case it isn't already in the database """
    print("Which movie do you want to add?")
    title = enter_movie_name()
    if storage.title_exists(title):
        print("Movie already exists in the database!")
        return

    try:
        storage.add_movie(title)
        print(f"Movie '{title}' added successfully.")
    except Exception as e:
        print(f"Error adding movie: {e}")


def command_delete_movie():
    """ Deletes a movie from the database """
    print("Which movie do you want to delete?")
    user_title = enter_movie_name()

    if storage.title_exists(user_title):
        title = user_title
    else:
        match = storage.find_similar_title(user_title)
        if not match or not confirmed_alternative_title({"title": match['title']}):
            print(f"Movie '{user_title}' doesn't exist!")
            return
        title = match['title']

    try:
        storage.delete_movie(title)
        print(f"Movie '{title}' successfully deleted.")
    except Exception as e:
        print(f"Error deleting movie: {e}")


def command_update_movie():
    """ Updates a movie in the database if it is available """
    print("Which movie do you want to update?")
    user_title = enter_movie_name()
    if storage.title_exists(user_title):
        title = user_title
    else:
        match = storage.find_similar_title(user_title)
        if not match or not confirmed_alternative_title({"title": match['title']}):
            print(f"Movie '{user_title}' doesn't exist!")
            return
        title = match['title']

    try:
        rating = enter_movie_rating()
        storage.update_movie(title, rating)
        print(f"Movie {title} successfully updated.")
    except Exception as e:
        print(f"Error updating movie: {e}")


def stats():
    """ Displays average and median rating alongside the best and worst rated movie """
    movies = storage.list_movies()
    all_ratings = []
    for movie in movies:
        if type(movie['rating']) == float:
            all_ratings.append(movie['rating'])
    all_ratings.sort()

    average_rating = (sum(all_ratings) / len(all_ratings))
    print(f"Average rating: {average_rating:.2f}")

    if len(all_ratings) % 2 == 0:           # Average of two middle values
        median = (all_ratings[len(all_ratings) // 2] + all_ratings[(len(all_ratings) // 2) - 1]) / 2
    else:           # middle value
        median = all_ratings[len(all_ratings) // 2]
    print(f"Median rating: {median:.2f}")

    max_rating = max(all_ratings)
    min_rating = min(all_ratings)

    for movie in movies:
        if movie['rating'] == max_rating:
            print(f"Best movie: {movie['title']} ({movie['year']}), {movie['rating']}")

    for movie in movies:
        if movie['rating'] == min_rating:
            print(f"Worst movie: {movie['title']} ({movie['year']}), {movie['rating']}")


def random_movie():
    """ Displays the user a random movie with title, release year and rating """
    movies = storage.list_movies()
    list_of_movies_with_year_and_rating = []
    for movie in movies:
        list_of_movies_with_year_and_rating.append((movie['title'], movie['year'], movie['rating']))

    chosen_movie = list_of_movies_with_year_and_rating[random.randrange(len(list_of_movies_with_year_and_rating))]
    print(f"Your movie for tonight: {chosen_movie[0]} ({chosen_movie[1]}), it's rated {chosen_movie[2]}")


def search_movie():
    """ Allows user to search for a part of a movie name. Handles invalid, incomplete or incorrectly written input """
    movies = storage.list_movies()
    print("Which movie you are looking for? (parts of movie names allowed)")
    user_title = enter_movie_name()

    for movie in movies:
        if user_title.lower() == movie['title'].lower():
            print(f"{movie['title']} ({movie['year']}), {movie['rating']}")
            return

        elif user_title.lower() in movie['title'].lower():
            if confirmed_alternative_title(movie):
                print(f"{movie['title']} ({movie['year']}), {movie['rating']}")
                return

    for movie in movies:
        if storage.find_similar_title(user_title):
            if confirmed_alternative_title(movie):
                print(f"{movie['title']} ({movie['year']}), {movie['rating']}")
                return

    print(f"Movie containing '{user_title}' doesn't exist!")


def sort_movies_by_rating():
    """ Lists movies sorted descending by rating """
    movies = storage.list_movies()
    movie_list_sorted_by_rating = []
    for movie in movies:
        if not type(movie['rating']) == float:
            continue
        movie_list_sorted_by_rating.append((movie['rating'], movie['title'], movie['year']))
    movie_list_sorted_by_rating.sort(reverse=True)

    for movie in movie_list_sorted_by_rating:
        print(f"{movie[1]} ({movie[2]}), {movie[0]}")


def sort_movies_by_release():
    """ Lists movies sorted by release year, ascending or descending """
    movies = storage.list_movies()
    movie_list_sorted_by_release = []
    for movie in movies:
        if not type(movie['year']) == int:
            continue
        movie_list_sorted_by_release.append((movie['year'], movie['title'], movie['rating']))
    if order_asc_or_desc():
        movie_list_sorted_by_release.sort(reverse=True)
    else:
        movie_list_sorted_by_release.sort(reverse=False)
    for movie in movie_list_sorted_by_release:
        print(f"{movie[0]}: {movie[1]}, {movie[2]}")


def filter_movies():
    """ Lists movies matching filter criteria like rating and release, based on user input """
    movies = storage.list_movies()
    minimum_rating = filter_options_with_leave_blank_option("minimum rating", "a number from 0 to 10")
    minimum_release = filter_options_with_leave_blank_option("start year", "a number from 0 to 2030")
    maximum_release = filter_options_with_leave_blank_option("end year", "a number from 0 to 2030")

    if not minimum_rating:
        minimum_rating = 0
    if not minimum_release:
        minimum_release = 0
    if not maximum_release:
        maximum_release = 2222

    movies_to_display = []
    for movie in movies:
        try:
            rating = float(movie['rating'])
            year = int(movie['year'])
        except (ValueError, TypeError):
            continue

        if rating >= minimum_rating and minimum_release <= year <= maximum_release:
            movies_to_display.append(movie)
    if len(movies_to_display) == 0:
        print("\nThere are no movies matching your criteria.")

    else:
        print(f"\nFiltered Movies ({len(movies_to_display)}):")
        for movie in movies_to_display:
            print(f"{movie['title']} ({movie['year']}): {movie['rating']}")


def create_and_save_rating_histogram():
    """ Creates and saves a histogram showing the rating distribution """
    movies = storage.list_movies()
    movie_ratings = []
    for movie in movies:
        if movie['rating'] == "N/A":
            continue
        movie_ratings.append(movie['rating'])

    mpl.hist(movie_ratings, 10)
    mpl.xlabel("Rating (0-10)")
    mpl.ylabel("Number of movies")

    file_name = input("Enter file name: ")
    while len(file_name) == 0:
        print("File name cannot be empty!")
        file_name = input("Enter file name: ")
    if not file_name.endswith(".jpg"):
        file_name += ".jpg"
    mpl.savefig(file_name)
    mpl.show()


def generate_movie_grid():
    """ Generates HTML code to display each movie at the website """
    movies = storage.list_movies()
    movies_sorted = sorted(movies,
                           key=lambda x: x["rating"] if isinstance(x['rating'], (int, float, str))
                                and str(x['rating']).replace(".", "", 1).isdigit() else 0,
                           reverse=True)
    movie_grid_html = ""
    for movie in movies_sorted:
        if movie['poster_url'] == "N/A" or movie['poster_url'] == "" or movie['poster_url'] is None:
            movie['poster_url'] = "https://upload.wikimedia.org/wikipedia/commons/6/65/No-Image-Placeholder.svg"
        movie_grid_html += (f'<li>\n\t<div class="movie">\n'
                            f'\t\t<img class="movie-poster"\n'
                            f'\t\t\tsrc="{movie['poster_url']}"/>\n'
                            f'\t\t<div class="movie-title">{movie['title']}</div>\n'
                            f'\t\t<div class="movie-year">{movie['year']}</div>\n'
                            f'\t\t<div class="movie-rating">rating: {movie['rating']}</div>\n'
                            f'\t\t</div>\n\t</li>\n\n')
    return movie_grid_html


def load_data_from_html(file_path):
    """ Accesses the HTML template """
    with open(file_path, "r") as original_html:
        return original_html.read()


def write_new_html_file(file_path, content):
    """ Saves the generated HTML code to a file """
    with open(file_path, "w") as new_html:
        return new_html.write(content)


def generate_website():
    """ Generates the website based on available information about all movies in the list """
    original_html_content = load_data_from_html('static/template_movie_grid.html')
    movie_grid = generate_movie_grid()
    updated_html_content = original_html_content.replace("__TEMPLATE_MOVIE_GRID__", movie_grid)
    write_new_html_file('index.html', updated_html_content)
    print("Website was generated successfully.")


menu_functions = {
    0: exit_application,
    1: command_list_movies,
    2: command_add_movie,
    3: command_delete_movie,
    4: command_update_movie,
    5: stats,
    6: random_movie,
    7: search_movie,
    8: sort_movies_by_rating,
    9: sort_movies_by_release,
    10: filter_movies,
    11: create_and_save_rating_histogram,
    12: generate_website
}
