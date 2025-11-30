'''

This file is used to load/save and book appoitments from the selected user role

'''
# First Commit
def load_appointments():
    appointments = []
    try:
        with open("appointments.txt", "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split(",")
                if len(parts) != 3:
                    continue
                date, time, stylist = parts
                appointments.append([date, time, stylist])
    except FileNotFoundError:
        pass
    return appointments

# Commit 2
def save_appointments(appointments):
    with open("appointments.txt", "w") as f:
        for date, time, stylist in appointments:
            f.write(f"{date},{time},{stylist}\n")

#Commit 3
def load_bookings():
    bookings = []
    try:
        with open("bookings.txt", "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split(",")
                if len(parts) != 4:
                    continue
                client, date, time, stylist = parts
                bookings.append([client, date, time, stylist])
    except FileNotFoundError:
        pass
    return bookings

#Commit 4
def save_bookings(bookings):
    with open("bookings.txt", "w") as f:
        for client, date, time, stylist in bookings:
            f.write(f"{client},{date},{time},{stylist}\n")