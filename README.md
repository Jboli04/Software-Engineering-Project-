Booking System
Stack: Python · File I/O · Role-Based Access

Overview:

Built with my team for our Software Engineering course, this project was less about code and more about how software actually gets made. Before writing a single function, we worked through who the users were, mapped out class diagrams, planned our functions, and designed a testing approach.

Then we built it: a command-line appointment booking system that keeps its data in files, checks who you are, and only lets you do what your role allows.

Features
Role assignment & verification: the system confirms who you are before it lets you act
Make an appointment: the system validates that the user exists and that the appointment can actually be made
Remove an appointment: cancel what you no longer need
Persistent storage: appointments are written to and read from a file, so nothing disappears when the program closes
Input validation: bad input gets caught at the door instead of crashing the party
How It Flows
 Start
   │
   ▼
 Verify user & role
   │
   ▼
 ┌───────────── Main Menu ─────────────┐
 │  1. Make an appointment             │
 │  2. Remove an appointment           │
 │  3. Exit                            │
 └─────────────────────────────────────┘
   │
   ▼
 Validate input → Check availability → Read/Write file
My Role: Lead Engineer

I oversaw and built most of the program logic, including:

Input validation functions
File read/write functions
The user menu and its flow
The checks that confirm a user exists and an appointment is valid
Getting Started
bash
git clone https://github.com/<your-username>/booking-system.git
cd booking-system
python main.py

(Adjust the filename to match your entry point.)

What I Learned
Planning first saves time later
Validation is a feature, not an afterthought
Working from class diagrams makes team coding far smoother
Simple file I/O is a great way to understand persistence
Team & Author

Built by a student team for a Software Engineering course. Lead Engineer: Jonathan Bolivar, Supporting Engineers: Emiliano Cantu, Vinh Dinh, Jose Canales
