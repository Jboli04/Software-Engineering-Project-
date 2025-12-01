
'''
This file is in charge of of the menu and actions for when the users select their account(Customer, Stylist, Admin)
'''


from data import save_appointments, save_bookings


# --------------------------------------------------- Check/Show Appointments ----------------------------------------------

def show_appointments(appointments):
    if not appointments:
        print("No available appointments.")
        return
    print("\nAvailable appointments:")

    # appt is [date, time, stylist] our counter i starts at 1
    #because if we start at 0 then our fist number in the list would be 0 and not 1 we are used to start a list with 1 not 0

    i = 1  # start counting 
    for appt in appointments:
        date, time, stylist = appt
        print(f"{i}. {date} at {time} with {stylist}")
        i += 1  # increase the counter each time
    print()


def show_bookings(bookings):
    if not bookings:
        print("No bookings.")
        return
    print("\nAll bookings:")

    # booking is [date, time, stylist] our counter i starts at 1
    #because if we start at 0 then our fist number in the list would be 0 and not 1 we are used to start a list with 1 not 0

    i = 1  
    for b in bookings:
        client, date, time, stylist = b
        print(f"{i}. {client} has {date} at {time} with {stylist}")
        i += 1  
    print()


# ------------------------------------------------------------------------------ Client (Customer) Menu ----------------------------------------------------------

def client_menu(client_name, appointments, bookings):
    while True:
        print(f"\nClient Menu ({client_name})")
        print("1. View available appointments")
        print("2. Book an appointment")
        print("3. View my appointments")
        print("4. Cancel my appointment")
        print("5. Log out")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            show_appointments(appointments)

        elif choice == "2":
            book_appointment_client(client_name, appointments, bookings)

        elif choice == "3":
            view_client_appointments(client_name, bookings)
        elif choice == "4":
            cancel_appointment_client(client_name, bookings, appointments)
        elif choice == "5":
            # save when leaving
            save_appointments(appointments)
            save_bookings(bookings)
            break
        
        else:
            print("Invalid choice, try again.")


def book_appointment_client(client_name, appointments, bookings):
    if not appointments:
        print("No appointments to book.")
        return

    show_appointments(appointments)

    choice_str = input("Select appointment number to book: ").strip()
    if not choice_str.isdigit():          # Makes sure the sure inputs a number 
        print("Invalid choice.")
        return
    choice = int(choice_str)
    
    #Validates if the choice is an option in the list sincw we start counting at 1 we check if choice is greater than 1 
    if choice < 1 or choice > len(appointments):          
        print("Choice out of range.")
        return

    date, time, stylist = appointments.pop(choice - 1)
    bookings.append([client_name, date, time, stylist])

    print(f"Booked {date} at {time} with {stylist}.")


def view_client_appointments(client_name, bookings):
    print()
    has_any = False
    for client, date, time, stylist in bookings:
        if client == client_name:
            if not has_any:
                print(f"Appointments for {client_name}:")
                has_any = True
            print(f"- {date} at {time} with {stylist}")
    if not has_any:
        print("You have no appointments.")
    print()

def cancel_appointment_client(client_name, bookings, appointments):
    # Filter bookings for this customer
    client_bookings = [b for b in bookings if b[0] == client_name]

    if not client_bookings:
        print("You have no appointments to cancel.")
        return

    print("\nYour booked appointments:")
    for i, (client, date, time, stylist) in enumerate(client_bookings, start=1):
        print(f"{i}. {date} at {time} with {stylist}")

    choice_str = input("Select the number of the appointment to cancel: ").strip()
    if not choice_str.isdigit():
        print("Invalid input. Please enter a number.")
        return
    choice = int(choice_str)

    if choice < 1 or choice > len(client_bookings):
        print("Choice out of range.")
        return

    # Remove from bookings and return to appointments
    to_remove = client_bookings[choice - 1]
    bookings.remove(to_remove)

    # Add back to available appointments
    date, time, stylist = to_remove[1], to_remove[2], to_remove[3]
    appointments.append([date, time, stylist])

    print(f"Cancelled appointment.")


# ------------------------------------------------------------------ Stylist Menu -------------------------------------------------------------------- 

def stylist_menu(stylist_name, appointments, bookings):
    while True:
        print(f"\nStylist Menu ({stylist_name})")
        print("1. View my open appointments")
        print("2. Add a new appointment slot")
        print("3. Remove one of my open appointment slots")
        print("4. Cancel a booked appointment with me")
        print("5. Log out")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            show_stylist_appointments(stylist_name, appointments)

        elif choice == "2":
            add_appointment_slot(stylist_name, appointments)

        elif choice == "3":
            remove_appointment_slot(stylist_name, appointments)
        elif choice == "4":
            cancel_appointment_stylist(stylist_name, bookings, appointments)

        elif choice == "5":
            save_appointments(appointments)
            save_bookings(bookings)
            break
        else:
            print("Invalid choice, try again.")


def show_stylist_appointments(stylist_name, appointments):
    print(f"\nOpen appointments for stylist {stylist_name}:")
    count = 0


    i = 1  
    for date, time, stylist in appointments:
        if stylist == stylist_name:
            print(f"{date} at {time}")
            count += 1
        i += 1  # increment counter

    if count == 0:
        print("No open appointments for you.")
    print()


def add_appointment_slot(stylist_name, appointments):
    month = input("Enter month(MM): ").strip() 
    day = input("Enter day(DD): ").strip()
    year = input("Enter year(YYYY): ").strip()

    # check if the inputs are valid
    if not month or not day or not year:
        print("Invalid date input.")
        return

    # Combine into a single date string
    date = f"{month}/{day}/{year}"

    # Ask user for time 
    time = input("Enter the time (Hour : Minutes): ").strip()
    if not time:
        print("Invalid time input.")
        return

    # Add appointment
    appointments.append([date, time, stylist_name])
    print("Appointment time frame has been added ")

def remove_appointment_slot(stylist_name, appointments):
    owned = []
    index = 0  # counter for the index
    for appt in appointments:
        date, time, stylist = appt
        if stylist == stylist_name:
            owned.append((index, appt))
        index += 1  # increment the counter each loop


    if not owned:
        print("You have no open appointments to remove.")
        return

    print("\nYour open appointment slots:")
    
    display_index = 1  # start  counter at 1
    for real_index, (date, time, stylist) in owned:
        print(f"{display_index}. {date} at {time}")
        display_index += 1  


    choice_str = input("Select number to remove: ").strip()
    if not choice_str.isdigit():
        print("Invalid choice.")
        return
    choice = int(choice_str)

    if choice < 1 or choice > len(owned):
        print("Choice out of range.")
        return

    real_index, (date, time, stylist) = owned[choice - 1]
    appointments.pop(real_index)
    print(f"Removed appointment {date} at {time}.")
def cancel_appointment_stylist(stylist_name, bookings, appointments):
    # Filter bookings for this stylist
    stylist_bookings = [b for b in bookings if b[3] == stylist_name]

    if not stylist_bookings:
        print("You have no booked appointments to cancel.")
        return

    print("\nBooked appointments with you:")
    for i, (client, date, time, stylist) in enumerate(stylist_bookings, start=1):
        print(f"{i}. {client} has {date} at {time}")

    choice_str = input("Select the number of the appointment to cancel: ").strip()
    if not choice_str.isdigit():
        print("Invalid input. Please enter a number.")
        return

    choice = int(choice_str)
    if choice < 1 or choice > len(stylist_bookings):
        print("Choice out of range.")
        return

    # Remove from bookings
    to_remove = stylist_bookings[choice - 1]
    bookings.remove(to_remove)

    # Option: add it back as an open appointment slot
    client, date, time, stylist = to_remove
    appointments.append([date, time, stylist_name])

    print(f"Cancelled {client}'s appointment on {date} at {time}. The slot is now open again.")



# ------------------------------------------------------------------------------------------- Admin (Manager) Menu ----------------------------------------------------------- 

def manager_menu(manager_name, appointments, bookings):
    while True:
        print(f"\nAdmin Menu ({manager_name})")
        print("1. View all open appointments")
        print("2. View all bookings")
        print("3. Add appointment slot (any stylist)")
        print("4. Delete an appointment slot")
        print("5. Cancel an appointment")
        print("6. Log out")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            show_appointments(appointments)

        elif choice == "2":
            show_bookings(bookings)

        elif choice == "3":
            add_appointment_any_stylist(appointments)

        elif choice == "4":
            delete_appointment_slot(appointments)

            break
        elif choice == "5":
           cancel_booking_admin(appointments, bookings)

        elif choice == "6":
            save_appointments(appointments)
            save_bookings(bookings)
            break
        else:
            print("Invalid choice, try again.")


def add_appointment_any_stylist(appointments):
    day = input("Enter the Month(MM): ").strip()
    month = input("Enter the Day(DD): ").strip()
    year = input("Enter the year(YYYY): ").strip()

    # Validate inputs
    if not day or not month or not year:
        print("Invalid date input.")
        return


    # Combine into MM-DD-YYYY
    date = f"{month}-{day}-{year}"

    # Collect time and stylist
    time = input("Enter time (Hour:Minutes): ").strip()
    stylist = input("Enter stylist name: ").strip()

    if not time or not stylist:
        print("Invalid input.")
        return

    # Add appointment
    appointments.append([date, time, stylist])
    print(f"Added appointment on {date} at {time} with stylist {stylist}.")


def delete_appointment_slot(appointments):
    if not appointments:
        print("No appointments to delete.")
        return

    show_appointments(appointments)
    choice_str = input("Select appointment number to delete: ").strip()
    if not choice_str.isdigit():
        print("Invalid choice.")
        return
    choice = int(choice_str)

    if choice < 1 or choice > len(appointments):
        print("Choice out of range.")
        return

    date, time, stylist = appointments.pop(choice - 1)
    print(f"Deleted appointment {date} at {time} with {stylist}.")


def cancel_booking_admin(appointments, bookings):
    if not bookings:
        print("There are no bookings to cancel.")
        return

    print("\nAll current bookings:")

    # manual counter starting at 1
    i = 1
    for b in bookings:
        client, date, time, stylist = b
        print(f"{i}. {client} has {date} at {time} with {stylist}")
        i += 1

    choice_str = input("Select the number of the booking to cancel: ").strip()
    if not choice_str.isdigit():
        print("Invalid input. Please enter a number.")
        return

    choice = int(choice_str)
    if choice < 1 or choice > len(bookings):
        print("Choice out of range.")
        return

    # Remove from bookings (1-based menu → 0-based index)
    client, date, time, stylist = bookings.pop(choice - 1)

    # Add back to available appointments
    appointments.append([date, time, stylist])

    # 🔹 Save updated data back to text files
    save_appointments(appointments)
    save_bookings(bookings)

    print(f"Cancelled booking for {client} on {date} at {time} with {stylist}.")

