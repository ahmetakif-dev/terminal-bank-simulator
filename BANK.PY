import os
import json
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
env_path = BASE_DIR / ".env"
load_dotenv(dotenv_path=env_path)

def getting_users_data():
    # --- reads the USERS_DATA from the .env file and converts it into a Python list. 
    raw_users = os.getenv("USERS_DATA")
    if not raw_users:
        return []
    try:
        return json.loads(raw_users)
    except json.JSONDecodeError as e:
        print(f"Error decoding USERS_DATA: {e}")
        return []

def save_users_data(users_list):
    # --- rewrites the updated user list back to the .env file.
    try:
        # --- Reading the existing .env file
        lines = []
        if env_path.exists():
            with open(env_path, "r", encoding="utf-8") as f:
                lines = f.readlines()

        # --- Updating the USERS_DATA line with the new JSON data
        new_json_str = json.dumps(users_list)
        users_data_found = False

        for i, line in enumerate(lines):
            if line.startswith("USERS_DATA="):
                lines[i] = f"USERS_DATA={new_json_str}\n"
                users_data_found = True
                break

        # --- If .env does not contain a USERS_DATA line, we append it to the end
        if not users_data_found:
            lines.append(f"USERS_DATA={new_json_str}\n")

        # --- Writing the updated lines back to the .env file
        with open(env_path, "w", encoding="utf-8") as f:
            f.writelines(lines)
            
        os.environ["USERS_DATA"] = new_json_str
        return True
    except Exception as e:
        print(f"Error saving to .env: {e}")
        return False

def register_user():
    # --- New user registration.
    print("\n--- NEW ACCOUNT REGISTRATION ---")
    users = getting_users_data()

    new_username = input("Choose a username: ").strip()
    
    if not new_username:
        print("Username cannot be empty!")
        return False

    # --- Check if the username already exists
    for u in users:
        if u.get("username") == new_username:
            print("This username is already taken. Please try another one.")
            return False

    new_pin = input("Choose a password/PIN: ").strip()
    if not new_pin:
        print("Password/PIN cannot be empty!")
        return False

    # --- Add the new user to the list
    new_user = {"username": new_username, "pin": new_pin}
    users.append(new_user)

    # --- Save the updated user list back to the .env file
    if save_users_data(users):
        print(f"Account successfully created for '{new_username}'! You can now log in.")
        return True
    else:
        print("Failed to save user data.")
        return False

def login_user():
    # --- Login existing user.
    print("\n--- LOGIN ---")
    users = getting_users_data()

    if not users:
        print("No registered users found. Please register first.")
        return False

    enter_users = input("Enter your username: ").strip()
    enter_pin = input("Enter your password/PIN: ").strip()

    for u in users:
        user_pwd = str(u.get("password") or u.get("pin") or "")
        if u.get("username") == enter_users and user_pwd == enter_pin:
            print(f"\nLogin successful! Welcome, {enter_users}.")
            return True

    print("Invalid username or password. Please try again.")
    return False

def main_menu():
    # --- Main Menu
    while True:
        print("\n=== BANKING SYSTEM ===")
        print("1. Login")
        print("2. Register (Create New Account)")
        print("3. Exit")
        
        choice = input("Select an option (1-3): ").strip()

        if choice == "1":
            if login_user():
                break
        elif choice == "2":
            register_user()
        elif choice == "3":
            print("Exiting the banking system.")
            break
        else:
            print("Invalid choice, please enter one of the options (1-3).")

if __name__ == "__main__":
    main_menu()