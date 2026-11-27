import os
from pymongo import MongoClient
from pymongo.errors import PyMongoError

def run_app():
    db_host = os.getenv("DB_HOST", "localhost")
    db_port = int(os.getenv("DB_PORT", "27017"))
    db_name = os.getenv("DB_NAME", "SF_library")

    try:
        client = MongoClient(
            host = db_host,
            port = db_port,
            serverSelectionTimeoutMS = 5000
        )
        client.admin.command("ping")
        db = client[db_name]
    except PyMongoError as err:
        print(f"Database could not connect: {err}")
        return

    while True:
        print("\nMain Menu")
        print("1. View Library Stats by Age Range")
        print("2. Update Library Information")
        print("3. Exit Application")

        choice = input("\nEnter your choice (1-3): ")

        if choice == '1':
            print("\nAvailable Age Ranges: ")
            print("-0 to 9 years -10 to 19 years -20 to 24 years")
            print("-25 to 34 years -35 to 44 years -45 to 54 years")
            print("-55 to 59 years -60 to 64 years -65 to 74 years")
            print("-75 years and over")

            target_age = input("\nType the age range to search: ").strip()

            pipeline = [
                {"$match": {"age_range": target_age}},
                {"$group": {
                    "_id": "$age_range",
                    "records": {"$sum": 1},
                    "checkouts": {"$sum": "$checkout_total"},
                    "renewals": {"$sum": "$renewal_total"}
                }}
            ]

            try:
                result = next(db.patron_activity.aggregate(pipeline), None)

                if result:
                    print(f"Age Group:     {result['_id']}")
                    print(f"Active Record:     {result['records']}")
                    print(f"Total Checkouts:     {result['checkouts']}")
                    print(f"Total Renewals:     {result['renewals']}")
                else:
                    print("\nNo data found for that input.")
            except PyMongoError as err:
                print(f"Error getting statistics: {err}")

        elif choice == '2':
            patron_input = input("\nEnter the Patron ID to update: ").strip()
            if not patron_input or not patron_input.isdigit():
                print("Error: Invalid Patron ID. Please try again with an appropriate numeric value.")
                continue

            print("\nNotification Choices: email, phone, print, none")
            user_choice = input("Enter new choice: ").strip().lower()

            if user_choice == 'email':
                code_val = 'z'
                has_email_val = True
            elif user_choice == 'phone':
                code_val = 'p'
                has_email_val = False
            elif user_choice == 'print':
                code_val = 'a'
                has_email_val = False
            elif user_choice == 'none':
                code_val = '-'
                has_email_val = False
            else:
                print("Error: Invalid choice. Please choose email, phone, print, or none.")
                continue

            try:
                result = db.patrons.update_one(
                    {"patron_id": int(patron_input)},
                    {"$set": {"notice_medium_code": code_val, "has_email": has_email_val}}
                )

                if result.matched_count > 0:
                    print(f"Update successful! Set preferences to '{user_choice}' (Code: '{code_val}') for Patron ID {patron_input}.")
                else:
                    print("\nPatron ID not found in database records.")
            except PyMongoError as err:
                print(f"Error updating database: {err}")

        elif choice == '3':
            print("\nShutting down SFILS application interface.")
            break
        else:
            print("\nInvalid menu choice. Please select 1, 2, or 3.")

    client.close()

if __name__ == "__main__":
    run_app()
