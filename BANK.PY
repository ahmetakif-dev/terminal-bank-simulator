import os
import json
import sys
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
from cure import latest_cure

# --- Load environment variables from .env file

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
                lines[i] = f"USERS_DATA='{new_json_str}'\n"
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

def log_transaction(username, transaction_type, amount, new_balance):
    # --- Log the transaction details to a log file.
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_line = f"[{timestamp}] {username:<10} | {transaction_type:<8} | Amount: ${amount:>7.2f} USD | New Balance: ${new_balance:>7.2f} USD\n"
    
    with open("history.txt", "a", encoding="utf-8") as log_file:
        log_file.write(log_line)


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
    new_user = {"username": new_username, "pin": new_pin, "balance": 0.0}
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
            return u  # Return the user dictionary for further processing

    print("Invalid username or password. Please try again.")
    return None

def bank_process(current_user):
    # --- Placeholder for the main banking process after successful login.
    print("\n--- BANKING SYSTEM ---")
    print("You are now logged in. Here you can perform banking operations.")
    # --- Additional banking functionalities would be implemented here.
    while True:
        print("\n1. Check Balance")
        print("2. Deposit Money")
        print("3. Withdraw Money")
        print("4. Currency Calculation")
        print("5. View Transaction History")
        print("6. Logout")
        choice = input("Select an option (1-6): ").strip()
        # --- BALANCE CHECKING
        if choice == "1":
            print("\nChecking balance...")            
            print(f"Balance: {current_user.get('balance', 0):.2f}$")

        # --- DEPOSITING MONEY
        elif choice == "2":
            print("\nDepositing money...")
            latest_cure()  # Fetch the latest currency rates before deposit
            deposit_type = input("\nEnter the type of deposit (TR/USD/EUR): ").strip().lower()

            try:
                deposit_amount = float(input("Enter the amount to deposit: "))
                if deposit_amount <= 0:
                    print("Deposit amount must be greater than zero.")
                    continue
            except ValueError:
                print("Invalid amount. Please enter a valid number.")
                continue    

            if deposit_type == "usd":
                usd_amount = deposit_amount

            elif deposit_type in ["tr","try","eur"]:
                try:
                    with open('cure.json', 'r', encoding='utf-8') as f:
                        rates = json.load(f)
                    if deposit_type in ["tr", "try"]:
                        usd_amount = deposit_amount / next((r['rate'] for r in rates if r['quote'] == 'TRY'), 1)

                    elif deposit_type == "eur":
                        usd_amount = deposit_amount / next((r['rate'] for r in rates if r['quote'] == 'EUR'), 1)
                    print(f"Converted Amount: {usd_amount:.2f}$")

                except (FileNotFoundError, json.JSONDecodeError) as e:
                    print(f"Error reading currency rates: {e}")
                    continue

            else:
                print("Invalid deposit type. Please enter TR, USD, or EUR.")
                continue
            
            usd_amount = round(usd_amount, 2)
            current_balance = float(current_user.get("balance", 0.0))
            current_user["balance"] = current_balance + usd_amount

            all_users = getting_users_data()
            for u in all_users:
                if u.get("username") == current_user.get("username"):
                    u["balance"] = current_user["balance"]
                    break
            if save_users_data(all_users):
                print(f"Deposit successful! New balance: {current_user['balance']:.2f}$")
                log_transaction(current_user["username"], "DEPOSIT", usd_amount, current_user["balance"])    

            else:
                print("Failed to update user data after deposit.")

        # --- WITHDRAWING MONEY
        elif choice == "3":
            print("\nWithdrawing money...")
            withdraw_amount = input("Enter the amount to withdraw (USD): ").strip()
            try:
                withdraw_amount = float(withdraw_amount)
                if withdraw_amount <= 0:
                    print("Withdrawal amount must be greater than zero.")
                    continue
                current_balance = float(current_user.get("balance", 0.0))
                if withdraw_amount > current_balance:
                    print("Insufficient balance for this withdrawal.")
                    continue
                current_user["balance"] = current_balance - withdraw_amount
                print(f"Withdrawal successful! New balance: {current_user['balance']:.2f}$")
                log_transaction(current_user["username"], "WITHDRAWAL", withdraw_amount, current_user["balance"])

            except ValueError:
                print("Invalid input. Please enter a valid number.")
                continue

        # --- CURRENCY CALCULATION
        elif choice == "4":
            print("Currency Calculating...")
            latest_cure()  # Fetch the latest currency rates before exchange
            try:
                with open('cure.json', 'r', encoding='utf-8') as f:
                    data = json.load(f)
                try_rate = 0.0
                eur_rate = 0.0
                if isinstance(data, list):
                    for item in data:
                        quote = item.get("quote","").upper()
                        rate = float(item.get("rate", 0.0))

                        if quote == "TRY":
                            try_rate = rate

                        elif quote == "EUR":
                            eur_rate = rate
                print("\n📈 [LIVE EXCHANGE RATES (Base: USD)]")
                print(f"💵 1 USD = {try_rate:.2f} TRY")
                print(f"💶 1 USD = {eur_rate:.2f} EUR")

            except (FileNotFoundError, json.JSONDecodeError) as e:
                print(f"Error reading currency rates: {e}")
                continue

        # --- TRANSACTION HISTORY
        elif choice == "5":
            print("\n--- TRANSACTION HISTORY ---")
            # --- Displaying the transaction history for the logged-in user
            current_username = current_user.get("username")
            
            try:
                with open("history.txt", "r", encoding="utf-8") as f:
                    logs = f.readlines()
                    
                # --- Filter logs for the current user
                user_logs = [line for line in logs if f"{current_username} " in line]
                if user_logs:
                    print(f"\nHistory for {current_username}:")
                    for log in user_logs:
                        print(log.strip())
                else:
                    print("No transaction history found for your account.")
                    
            except FileNotFoundError:
                print("No transaction history recorded yet.")

        elif choice == "6":
            print("\nLogging out...")
            main_menu()
            break

        else:
            print("Invalid choice, please enter one of the options (1-6).")

def main_menu():
    # --- getting the current user and displaying the main menu for login, registration, or exit.
    current_user = None
    # --- Main Menu
    while True:
        print("\n=== BANKING SYSTEM ===")
        print("1. Login")
        print("2. Register (Create New Account)")
        print("3. Exit")
        
        choice = input("\nSelect an option (1-3): ").strip()

        if choice == "1":
            logged_in_user = login_user()
            if logged_in_user:
                current_user = logged_in_user
                print(f"Welcome, {current_user['username']}!")
                bank_process(current_user)

        elif choice == "2":
            register_user()

        elif choice == "3":
            sys.exit("Exiting the banking system. Goodbye!")

        else:
            print("Invalid choice, please enter one of the options (1-3).")

if __name__ == "__main__":
    main_menu()