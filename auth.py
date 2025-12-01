
'''
This file is used to load and logging the users based on their role(Customer, Stylist, Admin) 
this will as validate if the user is in the users.txt file
'''

def login(role_input):
    user_files = open('users.txt', 'r')

    #login input
    user_input = input("Username: ").lower()
    pass_input = input("Password: ").lower()
    
    for line in user_files:
        line = line.strip()
        #skips blank lines
        if not line:
            continue
        
        #get user info of current line
        username, password, role = line.split(",")

        #test info with user file

        #test into with user file
        if(username == user_input and role == role_input):
            if(password == pass_input):
                return username
            
    user_files.close()
    #return false if login info is not found
    print("")
    print("Invalid Login Info\n")
    return False