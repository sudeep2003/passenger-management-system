from menus import (passenger_menu, route_menu, vehicle_menu,
                    trip_menu, booking_menu, payment_menu, report_menu)
from utils.display import print_header, print_error, print_success, pause
from utils.helpers import hash_password
from db.connection import get_connection


def login():
    print_header("Admin Login")
    username = input("  Username: ").strip()
    password = input("  Password: ").strip()

    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT * FROM admins WHERE username = ? AND password_hash = ?",
            (username, hash_password(password))
        )
        row = cur.fetchone()
    finally:
        conn.close()

    if not row:
        print_error("Invalid credentials.")
        pause()
        return

    print_success(f"Welcome, {username}!")
    _show_menu()


def _show_menu():
    while True:
        print_header("Admin Menu")
        print("  [1] Manage Passengers")
        print("  [2] Manage Routes")
        print("  [3] Manage Vehicles")
        print("  [4] Manage Trips")
        print("  [5] Manage Bookings")
        print("  [6] Manage Payments")
        print("  [7] Reports")
        print("  [0] Logout")

        choice = input("\n  Select: ").strip()
        if choice == "1":
            passenger_menu.show()
        elif choice == "2":
            route_menu.show()
        elif choice == "3":
            vehicle_menu.show()
        elif choice == "4":
            trip_menu.show()
        elif choice == "5":
            booking_menu.show_admin()
        elif choice == "6":
            payment_menu.show_admin()
        elif choice == "7":
            report_menu.show()
        elif choice == "0":
            print_success("Logged out.")
            break
        else:
            print_error("Invalid option.")
