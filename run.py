import movies

def main():
    while True:
        choice = movies.main_menu()
        try:
            movies.menu_functions[choice]()
        except KeyError:
            print("Invalid choice. Program expects a number from 0 to 12")
            continue

        input("\nPress enter to continue ")
        continue


if __name__ == "__main__":
    main()
