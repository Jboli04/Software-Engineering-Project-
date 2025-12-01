'''

Group 6 Software Engineering Project
Main File: main.py - Jonathan Bolivar
Auth File: auth.py -  Vinh Nguyen
Data File: data.py -  Jose Canales
Roles File: roles.py - Emiliano and Jonathan 

This is the main file that runs the program and shows the main menu to select user type
'''
#Main funtion start the program show the main menu and what functions need to be called based on what the user selects 
#These imports are what allow us to break up our code into seperate files and functions to allow us to break up project work

from auth import login
from data import load_appointments, load_bookings, save_appointments, save_bookings
from roles import client_menu, stylist_menu, manager_menu


#This is our Log In Page and Main Menu

def main():
    # Load data once at start
    appointments = load_appointments()
    bookings = load_bookings()

    while True:
        print("Select user Options")
        print("*************************************")
        print("1- Customer")
        print("2- Stylist")
        print("3- Admin")
        print("4- Exit")
        print("*************************************")

        user_data = input("Enter a Selection: ")
        print("")

        if user_data == "":
            print("Please select an option.\n")
            continue

        if not user_data.isdigit():
            print("Please enter a number.\n")
            continue

        user_data = int(user_data)

        if user_data == 1:
            # Customer login
            username = login("customer")
            if username:
                client_menu(username, appointments, bookings)

        elif user_data == 2:
            # Stylist login
            username = login("stylist")
            if username:
                stylist_menu(username, appointments, bookings)

        elif user_data == 3:
            # Admin login
            username = login("admin")
            if username:
                manager_menu(username, appointments, bookings)

        elif user_data == 4:
            save_appointments(appointments)
            save_bookings(bookings)
            print("Thank you for using our program. Have a good day!")
            break

        else:
            print("Invalid selection, please try again.\n")

        # Save after each loop in case changes were made
        save_appointments(appointments)
        save_bookings(bookings)


if __name__ == "__main__":
    main()
