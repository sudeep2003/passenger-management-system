from models import passenger as passenger_model
from menus import booking_menu, payment_menu
from utils.display import print_header, print_error, print_success, pause
from utils.validators import is_valid_email, is_valid_phone


def login():
    print_header("User Login")
    email = input("  Email: ").strip()
    password = input("  Password: ").strip()

    ok, result = passenger_model.login(email, password)
    if not ok:
        print_error(result)
        pause()
        return

    print_success(f"Welcome, {result['full_name']}!")
    _show_menu(result)


def register():
    print_header("User Registration")
    full_name = input("  Full Name: ").strip()
    phone = input("  Phone (10 digits): ").strip()
    email = input("  Email: ").strip()
    password = input("  Password: ").strip()
    address = input("  Address: ").strip()

    if not full_name or len(full_name) > 50:
        print_error("Full name is required (max 50 chars).")
        pause()
        return
    if not is_valid_phone(phone):
        print_error("Phone must be exactly 10 digits.")
        pause()
        return
    if not is_valid_email(email):
        print_error("Invalid email address.")
        pause()
        return
    if not password:
        print_error("Password cannot be empty.")
        pause()
        return
    if not address:
        print_error("Address cannot be empty.")
        pause()
        return

    ok, msg = passenger_model.register(full_name, phone, email, password, address)
    print_success(msg) if ok else print_error(msg)
    pause()


def _show_menu(passenger):
    while True:
        print_header(f"User Menu — {passenger['full_name']}")
        print("  [1] My Bookings")
        print("  [2] My Payments")
        print("  [3] My Profile")
        print("  [0] Logout")

        choice = input("\n  Select: ").strip()
        if choice == "1":
            booking_menu.show_user(passenger["passenger_id"])
        elif choice == "2":
            payment_menu.show_user(passenger["passenger_id"])
        elif choice == "3":
            _profile(passenger)
        elif choice == "0":
            print_success("Logged out.")
            break
        else:
            print_error("Invalid option.")


def _profile(passenger):
    print_header("My Profile")
    print(f"  Name    : {passenger['full_name']}")
    print(f"  Phone   : {passenger['phone']}")
    print(f"  Email   : {passenger['email']}")
    print(f"  Address : {passenger['address']}")
    print(f"  Status  : {passenger['status']}")
    pause()
