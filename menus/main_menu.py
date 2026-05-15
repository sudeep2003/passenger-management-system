from utils.display import print_header, print_error


def show(admin_login_fn, user_login_fn, user_register_fn):
    while True:
        print_header("Passenger Management System")
        print("  [1] Admin Login")
        print("  [2] User Login")
        print("  [3] User Register")
        print("  [0] Exit")

        choice = input("\n  Select: ").strip()
        if choice == "1":
            admin_login_fn()
        elif choice == "2":
            user_login_fn()
        elif choice == "3":
            user_register_fn()
        elif choice == "0":
            print("\n  Goodbye!\n")
            break
        else:
            print_error("Invalid option.")
